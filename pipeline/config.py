"""Commercial-safe model allowlist, combat FX guards, and pipeline configuration."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import FrozenSet

# Apache 2.0 / MIT commercially safe models only.
ALLOWED_TTS_BACKBONES: FrozenSet[str] = frozenset({
    "voxcpm2",      # Apache 2.0, native 48 kHz
    "qwen3_tts",    # Apache 2.0, 0.6B / 1.7B
    "orpheus_tts",  # Apache 2.0, 3B expressive
})

ALLOWED_VC_BACKBONES: FrozenSet[str] = frozenset({
    "seed_vc",      # Apache 2.0, zero-shot voice conversion
})

ALLOWED_MODELS: FrozenSet[str] = ALLOWED_TTS_BACKBONES | ALLOWED_VC_BACKBONES

# Explicitly blocked non-commercial or restricted-license weights.
BLOCKED_LICENSE_MODELS: FrozenSet[str] = frozenset({
    "f5_tts",
    "xtts_v2",
    "fish_s2_pro",
    "fish_speech",
    "cosyvoice_noncommercial",
})

# Combat, effort, and non-speech vocalizations must remain on original Ukrainian actor recordings.
COMBAT_FX_KEYWORDS: FrozenSet[str] = frozenset({
    "pain",
    "death",
    "dying",
    "hit_react",
    "hitreact",
    "wounded",
    "effort",
    "grunt",
    "groan",
    "cough",
    "laugh",
    "chuckle",
    "scream",
    "gasp",
    "breath_fx",
    "non_speech",
    "combat_fx",
    "choke",
})


class LicenseViolationError(ValueError):
    """Raised when a non-allowlisted or restricted-license model is requested."""


def validate_model_license(model_name: str, *, role: str = "any") -> str:
    """Validate that `model_name` is on the Apache 2.0 / MIT production allowlist."""
    normalized = model_name.strip().lower().replace("-", "_")
    if normalized in BLOCKED_LICENSE_MODELS:
        raise LicenseViolationError(
            f"Model '{model_name}' is blocked due to non-commercial / restricted licensing. "
            f"Allowed models: {sorted(ALLOWED_MODELS)}"
        )
    if role == "tts":
        valid = ALLOWED_TTS_BACKBONES
    elif role == "vc":
        valid = ALLOWED_VC_BACKBONES
    else:
        valid = ALLOWED_MODELS

    if normalized not in valid:
        raise LicenseViolationError(
            f"Model '{model_name}' is not in the commercially safe allowlist for role='{role}'. "
            f"Allowed: {sorted(valid)}"
        )
    return normalized


def is_combat_or_vocal_fx(line_id: str, tags: list[str] | None = None, text: str = "") -> bool:
    """Return True if a line is combat/pain/effort/non-speech FX that must stay Ukrainian."""
    haystack_parts = [line_id.lower()]
    if tags:
        haystack_parts.extend(t.lower() for t in tags)
    haystack = " ".join(haystack_parts)
    for kw in COMBAT_FX_KEYWORDS:
        if kw in haystack:
            return True
    stripped = text.strip()
    if not stripped:
        return True
    if (stripped.startswith("[") and stripped.endswith("]")) or (
        stripped.startswith("(") and stripped.endswith(")")
    ):
        inner = stripped[1:-1].lower()
        if any(kw in inner for kw in COMBAT_FX_KEYWORDS):
            return True
    return False


@dataclass(frozen=True)
class PipelineConfig:
    """Top-level configuration for the hybrid offline voice pipeline."""

    tts_backbone: str = "voxcpm2"
    vc_backbone: str = "seed_vc"
    glottis_bin: str = "glottis"
    target_sample_rate: int = 48_000
    target_bit_depth: int = 24
    target_lufs: float = -23.0
    true_peak_ceiling_dbtp: float = -1.0
    pad_ms: float = 50.0
    tournament_max_takes: int = 4
    tournament_seed_step: int = 1000
    tournament_early_exit_score: float = 0.90
    stalker_lexicon: FrozenSet[str] = field(
        default_factory=lambda: frozenset({
            "skif", "rihter", "richter", "boroda", "faust", "sram", "scar",
            "zalissya", "chornobyl", "pripyat", "monolith", "noontide", "malachite",
            "rostok", "zaton", "yaniv", "duga", "sircaa", "korshunov", "dalin",
            "strelok", "sidorovich", "cordon", "sultansk", "agatha", "hermann",
            "stalker", "stalkers", "emissions", "emission", "artifact", "artifacts",
            "bloodsucker", "controller", "pseudogiant", "burer", "snork", "chimera",
        })
    )

    def __post_init__(self) -> None:
        validate_model_license(self.tts_backbone, role="tts")
        validate_model_license(self.vc_backbone, role="vc")
