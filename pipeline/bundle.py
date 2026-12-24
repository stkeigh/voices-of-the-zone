"""Model-agnostic Character Bundle schema for Voices of the Zone."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Literal, Optional


AccentStrategy = Literal["direct_anchor", "donor_vc"]


@dataclass
class QCThresholds:
    min_speaker_cosine: float = 0.72
    min_duration_ratio: float = 0.75
    max_duration_ratio: float = 1.35
    min_short_line_speech_s: float = 0.40
    max_dc_offset: float = 0.01
    max_unprompted_gap_s: float = 0.60


@dataclass
class DeliveryAnchors:
    calm: List[str] = field(default_factory=list)
    urgent: List[str] = field(default_factory=list)
    whisper: List[str] = field(default_factory=list)
    radio: List[str] = field(default_factory=list)

    def select(self, delivery: str) -> Optional[str]:
        """Return best matching anchor path for requested delivery with graceful fallback."""
        key = delivery.strip().lower()
        mapping = {
            "whisper": self.whisper,
            "calm": self.calm,
            "conversational": self.calm,
            "urgent": self.urgent,
            "shouting": self.urgent,
            "radio": self.radio,
        }
        primary = mapping.get(key, self.calm)
        if primary:
            return primary[0]
        for fallback in (self.calm, self.urgent, self.whisper, self.radio):
            if fallback:
                return fallback[0]
        return None


@dataclass
class CharacterBundle:
    """Model-agnostic character profile combining neural anchors, ECAPA centroid, and .glottis."""

    speaker_id: str
    display_name: str
    source_lang: str = "uk"
    bundle_version: str = "1.0"
    glottis_profile: str = ""
    identity_embedding_path: str = ""
    accent_strategy: AccentStrategy = "donor_vc"
    accent_donor_id: Optional[str] = None
    delivery_anchors: DeliveryAnchors = field(default_factory=DeliveryAnchors)
    qc_thresholds: QCThresholds = field(default_factory=QCThresholds)

    def validate(self) -> None:
        if not self.speaker_id or not self.speaker_id.strip():
            raise ValueError("speaker_id must be non-empty")
        if self.accent_strategy not in ("direct_anchor", "donor_vc"):
            raise ValueError(f"Unsupported accent_strategy: {self.accent_strategy}")
        if self.accent_strategy == "donor_vc" and not self.accent_donor_id:
            raise ValueError("accent_donor_id is required when accent_strategy == 'donor_vc'")
        if not (0.0 <= self.qc_thresholds.min_speaker_cosine <= 1.0):
            raise ValueError("min_speaker_cosine must be in [0.0, 1.0]")
        if self.qc_thresholds.min_duration_ratio <= 0 or (
            self.qc_thresholds.min_duration_ratio >= self.qc_thresholds.max_duration_ratio
        ):
            raise ValueError("Invalid duration ratio bounds")

    def to_dict(self) -> Dict:
        return asdict(self)

    def save(self, path: str | Path) -> Path:
        self.validate()
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        return out

    @classmethod
    def load(cls, path: str | Path) -> "CharacterBundle":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        bundle = cls(
            speaker_id=raw["speaker_id"],
            display_name=raw["display_name"],
            source_lang=raw.get("source_lang", "uk"),
            bundle_version=raw.get("bundle_version", "1.0"),
            glottis_profile=raw.get("glottis_profile", ""),
            identity_embedding_path=raw.get("identity_embedding_path", ""),
            accent_strategy=raw.get("accent_strategy", "donor_vc"),
            accent_donor_id=raw.get("accent_donor_id"),
            delivery_anchors=DeliveryAnchors(**raw.get("delivery_anchors", {})),
            qc_thresholds=QCThresholds(**raw.get("qc_thresholds", {})),
        )
        bundle.validate()
        return bundle
