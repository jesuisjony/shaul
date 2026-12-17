import argparse
import json
import re
from datetime import date

from check_transcript_note_quality import HEADING_RE, STANDARD_HEADINGS, prose_words
from source_audit import ROOT, report

INVENTORY = ROOT / "data/transcript-note-remediation.json"
POLICY = "Remediate before using as an authoring model; do not delete source attribution."
FINDINGS = {
    "needs at least two transcript-specific thematic sections": "insufficient_thematic_development",
    "needs a Mapa de la enseñanza de Eric traceability section": "missing_eric_map",
    "Lectura inicial is not a sufficient development section": "lectura_only",
    "traceability map needs at least three entries": "incomplete_eric_map",
    "contains unnormalized Hebrew slash segmentation": "hebrew_segmentation",
    "exposes a private transcript path": "private_path",
}


def issue(reason):
    match = re.fullmatch(r"only \d+ substantive prose words \(minimum (\d+)\)", reason)
    if match:
        return f"under_{match[1]}_substantive_words"
    if reason not in FINDINGS:
        raise ValueError("Unrecognized quality finding")
    return FINDINGS[reason]


def snapshot(failures, generated_at, root=ROOT):
    notes = []
    for path, reasons in sorted(failures.items()):
        text = (root / path).read_text(encoding="utf-8")
        headings = [heading.strip().lower() for heading in HEADING_RE.findall(text)]
        if any("private/transcripts/" in h for h in headings):
            raise ValueError("Cannot publish a private path in a remediation heading")
        notes.append({
            "path": path,
            "issues": [issue(reason) for reason in reasons],
            "substantive_words": prose_words(text),
            "thematic_sections": [h for h in headings if h not in STANDARD_HEADINGS],
        })
    return {
        "generated_at": generated_at,
        "policy": POLICY,
        "total_notes_requiring_remediation": len(notes),
        "notes": notes,
    }


def update(failures, write, target=INVENTORY, root=ROOT):
    previous = json.loads(target.read_text(encoding="utf-8"))
    current = snapshot(failures, previous["generated_at"], root)
    if current == previous:
        return
    if not write:
        raise SystemExit("Stale remediation inventory. Review changes and rerun with --write.")
    current["generated_at"] = date.today().isoformat()
    target.write_text(json.dumps(current, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Check the remediation inventory against the note gate")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    update(report()["failures"], args.write)
