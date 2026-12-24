"""Commercially safe hybrid render engine (VoxCPM2/Qwen3-TTS/Orpheus + Seed-VC + prosody transfer)."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, Optional, Tuple

import numpy as np

from .bundle import CharacterBundle
from .config import PipelineConfig, is_combat_or_vocal_fx, validate_model_license


@dataclass
class LineProsody:
    duration_s: float = 2.0
    active_speech_s: float = 1.6
    inferred_delivery: str = "calm"
    inferred_effort: float = 0.45
    pauses_s: list = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.pauses_s is None:
            self.pauses_s = []

    @property
    def max_pause_s(self) -> float:
        if not self.pauses_s:
            return 0.0
        return max(float(end - start) for start, end in self.pauses_s)

    @classmethod
    def from_json(cls, path: str | Path) -> "LineProsody":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(
            duration_s=float(raw.get("duration_s", 2.0)),
            active_speech_s=float(raw.get("active_speech_s", 1.6)),
            inferred_delivery=str(raw.get("inferred_delivery", "calm")),
            inferred_effort=float(raw.get("inferred_effort", 0.45)),
            pauses_s=raw.get("pauses_s", []),
        )


@dataclass
class RenderDecision:
    line_id: str
    mode: str  # "bypass_uk_fx" | "direct_anchor" | "donor_vc" | "scratch_vc"
    tts_backbone: Optional[str]
    vc_backbone: Optional[str]
    anchor_wav: Optional[str]
    delivery: str
    samples: Optional[np.ndarray] = None
    sample_rate: int = 48_000


def extract_uk_prosody(
    uk_wav: Path,
    out_json: Path,
    *,
    glottis_bin: str = "glottis",
) -> LineProsody:
    """Invoke `glottis --extract-prosody` on the original Ukrainian line WAV."""
    out_json.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [glottis_bin, "--extract-prosody", str(uk_wav), "--out-json", str(out_json)],
        check=True,
    )
    return LineProsody.from_json(out_json)


class HybridRenderEngine:
    """Orchestrates commercially safe TTS + Seed-VC accent/identity transfer."""

    def __init__(
        self,
        config: PipelineConfig,
        *,
        tts_fn: Callable[[str, str, str, int, LineProsody], Tuple[np.ndarray, int]],
        vc_fn: Optional[Callable[[np.ndarray, int, str, int], Tuple[np.ndarray, int]]] = None,
        donor_anchors: Optional[Dict[str, str]] = None,
    ) -> None:
        validate_model_license(config.tts_backbone, role="tts")
        validate_model_license(config.vc_backbone, role="vc")
        self.config = config
        self.tts_fn = tts_fn
        self.vc_fn = vc_fn
        self.donor_anchors = donor_anchors or {}

    def render_line(
        self,
        *,
        line_id: str,
        english_text: str,
        bundle: CharacterBundle,
        seed: int,
        prosody: Optional[LineProsody] = None,
        line_tags: Optional[list[str]] = None,
        scratch_track: Optional[Tuple[np.ndarray, int]] = None,
    ) -> RenderDecision:
        """Render a single English dialogue line or bypass combat/vocal FX."""
        if is_combat_or_vocal_fx(line_id, tags=line_tags, text=english_text):
            return RenderDecision(
                line_id=line_id,
                mode="bypass_uk_fx",
                tts_backbone=None,
                vc_backbone=None,
                anchor_wav=None,
                delivery="fx",
            )

        line_prosody = prosody or LineProsody()
        target_anchor = bundle.delivery_anchors.select(line_prosody.inferred_delivery)
        if not target_anchor:
            raise ValueError(f"CharacterBundle '{bundle.speaker_id}' has no delivery anchors")

        if scratch_track is not None:
            if self.vc_fn is None:
                raise RuntimeError("vc_fn is required for scratch-track voice conversion")
            converted, sr = self.vc_fn(scratch_track[0], scratch_track[1], target_anchor, seed)
            return RenderDecision(
                line_id=line_id,
                mode="scratch_vc",
                tts_backbone=None,
                vc_backbone=self.config.vc_backbone,
                anchor_wav=target_anchor,
                delivery=line_prosody.inferred_delivery,
                samples=converted,
                sample_rate=sr,
            )

        if bundle.accent_strategy == "direct_anchor":
            audio, sr = self.tts_fn(
                self.config.tts_backbone, english_text, target_anchor, seed, line_prosody
            )
            return RenderDecision(
                line_id=line_id,
                mode="direct_anchor",
                tts_backbone=self.config.tts_backbone,
                vc_backbone=None,
                anchor_wav=target_anchor,
                delivery=line_prosody.inferred_delivery,
                samples=audio,
                sample_rate=sr,
            )

        if self.vc_fn is None:
            raise RuntimeError("vc_fn is required when accent_strategy == 'donor_vc'")
        donor_id = bundle.accent_donor_id or ""
        donor_wav = self.donor_anchors.get(donor_id)
        if not donor_wav:
            raise ValueError(f"Missing donor anchor wav for accent_donor_id='{donor_id}'")

        donor_audio, donor_sr = self.tts_fn(
            self.config.tts_backbone, english_text, donor_wav, seed, line_prosody
        )
        converted, sr = self.vc_fn(donor_audio, donor_sr, target_anchor, seed)
        return RenderDecision(
            line_id=line_id,
            mode="donor_vc",
            tts_backbone=self.config.tts_backbone,
            vc_backbone=self.config.vc_backbone,
            anchor_wav=target_anchor,
            delivery=line_prosody.inferred_delivery,
            samples=converted,
            sample_rate=sr,
        )
