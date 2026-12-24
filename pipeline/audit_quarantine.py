"""Audit progress.jsonl for silent missing-word failures and quarantine broken takes."""

from __future__ import annotations

import argparse
import json
import shutil
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


MISSING_WORDS_MARKER = "missing words"


@dataclass
class QuarantineAuditReport:
    total_rows: int = 0
    flagged_ok_rows: int = 0
    already_quarantined_rows: int = 0
    by_speaker: Dict[str, int] = field(default_factory=dict)
    flagged_line_ids: List[str] = field(default_factory=list)


def is_silent_failure_row(row: Dict) -> bool:
    """Return True if a progress.jsonl row claims ok=True despite a missing-words error."""
    if not row.get("ok", False):
        return False
    err = str(row.get("error") or "").lower()
    return MISSING_WORDS_MARKER in err


def audit_progress_jsonl(
    progress_path: str | Path,
    *,
    quarantine_dir: Optional[str | Path] = None,
    rewrite_progress: bool = False,
    dry_run: bool = True,
) -> QuarantineAuditReport:
    """Scan progress.jsonl, report silent-failure rows, and optionally quarantine them."""
    src = Path(progress_path)
    report = QuarantineAuditReport()
    speaker_counts: Counter[str] = Counter()
    updated_rows: List[Dict] = []

    with src.open("r", encoding="utf-8") as fh:
        for raw_line in fh:
            line = raw_line.strip()
            if not line:
                continue
            row = json.loads(line)
            report.total_rows += 1

            if row.get("status") == "quarantined" and not row.get("ok", True):
                report.already_quarantined_rows += 1
                updated_rows.append(row)
                continue

            if is_silent_failure_row(row):
                report.flagged_ok_rows += 1
                speaker_id = str(row.get("speaker_id") or row.get("speaker") or "unknown")
                line_id = str(row.get("line_id") or row.get("id") or f"row_{report.total_rows}")
                speaker_counts[speaker_id] += 1
                report.flagged_line_ids.append(line_id)

                if not dry_run:
                    wav_path_str = row.get("wav") or row.get("out_wav")
                    if quarantine_dir and wav_path_str:
                        wav_path = Path(wav_path_str)
                        if wav_path.exists():
                            dest_dir = Path(quarantine_dir) / speaker_id
                            dest_dir.mkdir(parents=True, exist_ok=True)
                            dest = dest_dir / wav_path.name
                            shutil.move(str(wav_path), str(dest))
                            row["wav"] = str(dest)
                    row["ok"] = False
                    row["status"] = "quarantined"
                updated_rows.append(row)
            else:
                updated_rows.append(row)

    report.by_speaker = dict(sorted(speaker_counts.items()))

    if rewrite_progress and not dry_run:
        backup = src.with_suffix(src.suffix + ".bak")
        shutil.copy2(src, backup)
        with src.open("w", encoding="utf-8") as fh:
            for row in updated_rows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    return report


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit progress.jsonl for silent ok:true missing-word rows and quarantine them."
    )
    parser.add_argument("progress_jsonl", help="Path to progress.jsonl")
    parser.add_argument("--quarantine-dir", default="quarantine", help="Destination quarantine directory")
    parser.add_argument("--apply", action="store_true", help="Move flagged WAVs and rewrite progress.jsonl")
    args = parser.parse_args(argv)

    dry_run = not args.apply
    report = audit_progress_jsonl(
        args.progress_jsonl,
        quarantine_dir=args.quarantine_dir,
        rewrite_progress=args.apply,
        dry_run=dry_run,
    )
    mode = "DRY-RUN" if dry_run else "APPLIED"
    print(f"[{mode}] total_rows={report.total_rows} flagged_ok_rows={report.flagged_ok_rows}")
    for spk, cnt in report.by_speaker.items():
        print(f"  {spk}: {cnt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
