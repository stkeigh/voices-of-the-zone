"""Inventory CSV parser, composite SID suffix resolver, speaker aliases, and physical line cues."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set


SPEAKER_ALIASES: Dict[str, str] = {
    "german": "professor_german",
    "sustyj": "sustryj",
}

TRAILING_TAKE_MARKERS = (
    "_anchor_plus",
    "_anchor",
    "_experimental_plus",
    "_experimental",
    "_pilot",
    "_votz",
)


def normalize_speaker_id(speaker_id: str) -> str:
    """Normalize speaker_id to canonical roster identifier."""
    clean = speaker_id.strip().lower()
    return SPEAKER_ALIASES.get(clean, clean)


def resolve_sid_from_stem(
    stem: str,
    known_speakers: Optional[Iterable[str]] = None,
) -> str:
    """Extract full dialogue SID from a rendered WAV stem without breaking composite/VO_ names."""
    working = stem.strip()
    for marker in TRAILING_TAKE_MARKERS:
        if working.endswith(marker):
            working = working[: -len(marker)]
            break

    speakers: Set[str] = set(SPEAKER_ALIASES.keys()) | set(SPEAKER_ALIASES.values())
    if known_speakers is not None:
        speakers.update(s.strip() for s in known_speakers if s and s.strip())

    sorted_speakers = sorted(speakers, key=len, reverse=True)

    for spk in sorted_speakers:
        suffix = f"_{spk}"
        if working.endswith(suffix) and len(working) > len(suffix):
            return working[: -len(suffix)]
        m = re.match(rf"^(.+)_{re.escape(spk)}_(\d{{6,}})$", working)
        if m:
            return m.group(1)

    m_num = re.match(r"^(\d+)_[a-z][a-z0-9_]*$", working)
    if m_num:
        return m_num.group(1)

    return working


@dataclass(frozen=True)
class PhysicalLineCue:
    """Physical post-processing parameters inferred for `glottis --post-wav`."""

    respirator: str = "none"
    constriction: float = 0.0
    biometrics: str = "healthy"
    is_radio: bool = False

    @property
    def requires_glottis_post(self) -> bool:
        return (
            self.respirator != "none"
            or self.constriction > 0.01
            or self.biometrics != "healthy"
        )


def infer_physical_cue(
    *,
    sid: str,
    speaker_id: str,
    quest_group: str = "",
    en_text: str = "",
    tags: Sequence[str] = (),
) -> PhysicalLineCue:
    """Infer subtle physical constriction, respirator cavity, and radio state from line metadata."""
    meta = " ".join([sid, quest_group, *tags]).lower()
    text_l = en_text.lower()

    is_radio = any(k in meta for k in ("radio", "pda", "intercom", "walkie", "broadcast"))

    respirator = "none"
    if any(k in meta for k in ("seva", "ecologist_suit", "x18", "x16", "x3", "psi_field")):
        respirator = "seva"
    elif any(k in meta for k in ("gp5", "gasmask", "gas_mask", "respirator", "toxic", "radiation_heavy")):
        respirator = "gp5"

    constriction = 0.0
    biometrics = "healthy"
    if speaker_id == "duh" or any(k in meta for k in ("dying", "bleeding", "injured", "strangled")):
        constriction = 0.55
        biometrics = "clenched_grit"
    elif any(k in meta for k in ("sprint", "ambush", "siege", "combat_talk", "emission_run")):
        constriction = 0.25
        biometrics = "panicked"
    elif "freezing" in meta or "blizzard" in meta:
        constriction = 0.15
        biometrics = "freezing"
    elif "..." in text_l and any(w in text_l for w in ("cough", "blood", "can't breathe", "choking")):
        constriction = 0.45
        biometrics = "parched"

    return PhysicalLineCue(
        respirator=respirator,
        constriction=constriction,
        biometrics=biometrics,
        is_radio=is_radio,
    )


@dataclass
class InventoryLine:
    sid: str
    speaker_id: str
    raw_speaker_id: str
    en_text: str
    uk_text: str = ""
    action: str = "synthesize_english"
    quest_group: str = ""
    uk_wav: str = ""
    en_wav: str = ""
    target_duration_s: float = 0.0
    tags: List[str] = field(default_factory=list)

    @property
    def should_synthesize_english(self) -> bool:
        return self.action.strip().lower() == "synthesize_english" and bool(self.en_text.strip())


def load_inventory_csv(
    csv_path: str | Path,
    *,
    speakers: Optional[Iterable[str]] = None,
    only_synthesize_english: bool = False,
    limit_per_speaker: Optional[int] = None,
) -> List[InventoryLine]:
    """Load `voice_inventory.csv` with canonical speaker alias normalization and action filtering."""
    allowed: Optional[Set[str]] = None
    if speakers is not None:
        allowed = {normalize_speaker_id(s) for s in speakers}

    counts: Dict[str, int] = {}
    lines: List[InventoryLine] = []

    with Path(csv_path).open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            raw_spk = (row.get("speaker_id") or row.get("speaker") or "").strip()
            if not raw_spk:
                continue
            canon_spk = normalize_speaker_id(raw_spk)
            if allowed is not None and canon_spk not in allowed:
                continue

            sid = (row.get("sid") or row.get("line_id") or row.get("id") or "").strip()
            if not sid:
                continue

            action = (row.get("action") or "synthesize_english").strip()
            en_text = (row.get("en_text") or row.get("english") or row.get("text") or "").strip()
            uk_text = (row.get("uk_text") or row.get("ukrainian") or "").strip()
            quest_group = (row.get("quest_group") or row.get("group") or "").strip()
            uk_wav = (row.get("uk_wav") or "").strip()
            en_wav = (row.get("en_wav") or "").strip()
            dur_raw = (row.get("duration_s") or row.get("en_duration_s") or row.get("uk_duration_s") or "0").strip()
            try:
                dur_s = float(dur_raw)
            except ValueError:
                dur_s = 0.0

            raw_tags = (row.get("tags") or "").strip()
            tags = [t.strip() for t in raw_tags.split(";") if t.strip()] if raw_tags else []

            item = InventoryLine(
                sid=sid,
                speaker_id=canon_spk,
                raw_speaker_id=raw_spk,
                en_text=en_text,
                uk_text=uk_text,
                action=action,
                quest_group=quest_group,
                uk_wav=uk_wav,
                en_wav=en_wav,
                target_duration_s=dur_s,
                tags=tags,
            )

            if only_synthesize_english and not item.should_synthesize_english:
                continue

            if limit_per_speaker is not None:
                seen = counts.get(canon_spk, 0)
                if seen >= limit_per_speaker:
                    continue
                counts[canon_spk] = seen + 1

            lines.append(item)

    return lines
