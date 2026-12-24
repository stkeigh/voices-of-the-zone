"""Hybrid Neural-Physics offline voice pipeline for Voices of the Zone (S.T.A.L.K.E.R. 2)."""

from .bundle import CharacterBundle, DeliveryAnchors, QCThresholds
from .config import (
    ALLOWED_TTS_BACKBONES,
    ALLOWED_VC_BACKBONES,
    BLOCKED_LICENSE_MODELS,
    PipelineConfig,
    is_combat_or_vocal_fx,
    validate_model_license,
)
from .sid_resolver import (
    SPEAKER_ALIASES,
    InventoryLine,
    PhysicalLineCue,
    infer_physical_cue,
    load_inventory_csv,
    normalize_speaker_id,
    resolve_sid_from_stem,
)

__all__ = [
    "ALLOWED_TTS_BACKBONES",
    "ALLOWED_VC_BACKBONES",
    "BLOCKED_LICENSE_MODELS",
    "SPEAKER_ALIASES",
    "PipelineConfig",
    "CharacterBundle",
    "QCThresholds",
    "DeliveryAnchors",
    "InventoryLine",
    "PhysicalLineCue",
    "infer_physical_cue",
    "is_combat_or_vocal_fx",
    "load_inventory_csv",
    "normalize_speaker_id",
    "resolve_sid_from_stem",
    "validate_model_license",
]
