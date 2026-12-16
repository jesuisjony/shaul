"""Read public Eric inventory and run the unchanged repository-wide note gate."""
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict

from report_authoring_coverage import CONTENT, ID_RE, INVENTORY, ROOT


def observations(ids):
    path = ROOT / "data/eric-caption-observations.json"
    result = {}
    for row in json.loads(path.read_text())["recordings"]:
        key = row["video_id"]
        if key not in ids or key in result or row["url"] != f"https://www.youtube.com/watch?v={key}":
            raise ValueError(f"Invalid observation identity: {key}")
        if row.get("status") == "private":
            state = "private"
        elif row["has_transcript"]:
            state = "captions_observed"
        else:
            state = "no_captions_observed"
        result[key] = {"availability": state, "observation": row}
    return result


def review_queue(failures, notes, registered):
    """Separate shared citations and missing source IDs from editorial findings."""
    references = defaultdict(set)
    for key, paths in notes.items():
        for path in paths:
            references[path].add(key)
    queue = []
    for path, reasons in sorted(failures.items()):
        keys = references[path]
        queue.append({
            "note": path,
            "findings": sorted(reasons),
            "registered_ids": sorted(keys & registered),
            "other_ids": sorted(keys - registered),
            "shared_ids": sorted(key for key in keys if len(set(notes[key])) > 1),
        })
    return queue


def report():
    videos = json.loads(INVENTORY.read_text())["videos"]
    ids = {v["id"] for v in videos}
    notes = defaultdict(list)
    for path in sorted(CONTENT.rglob("*.md")):
        for key in sorted(set(ID_RE.findall(path.read_text()))):
            notes[key].append(str(path.relative_to(ROOT)))
    evidence = defaultdict(list)
    for name in ("missing-transcripts", "non-expository-sources"):
        for entry in json.loads((ROOT / f"data/{name}.json").read_text())["entries"]:
            key = entry.get("video_id") or entry["source_id"].removeprefix("youtube:")
            evidence[key].append(entry.get("status") or entry["classification"])
    attempts = defaultdict(list)
    for file in sorted((ROOT / "data/status").glob("ericdejes.*.jsonl")):
        for line in file.read_text().splitlines():
            entry = json.loads(line)
            key = entry.get("video_id")
            if key in ids and key not in notes:
                attempts[key].append({"log": file.name, **{
                    field: entry[field] for field in ("status", "segments", "language", "started_at")
                    if field in entry
                }})
    pending = {
        key: {"url": f"https://www.youtube.com/watch?v={key}", "ledger": sorted(set(evidence.get(key, []))),
              "attempts": attempts.get(key, [])}
        for key in sorted(ids - notes.keys())
    }
    check = subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_transcript_note_quality.py")],
        text=True, stdout=subprocess.PIPE
    )
    checked, count, *rows = check.stdout.splitlines()
    if count != f"quality_failures={len(rows)}" or check.returncode != int(bool(rows)):
        raise RuntimeError("Unexpected quality gate output")
    failures = defaultdict(list)
    for row in rows:
        path, reason = row.split(".md: ", 1)
        failures[path + ".md"].append(reason)
    return {
        "public_checks": observations(ids),
        "eric_registered": len(ids),
        "eric_linked": len(ids & notes.keys()),
        "eric_pending": pending,
        "linked_with_ledger_history": {k: evidence[k] for k in sorted(notes.keys() & evidence.keys())},
        "multiple_note_references": {k: v for k, v in notes.items() if len(v) > 1},
        "checked_notes": int(checked.split("=")[1]),
        "failing_notes": len(failures),
        "quality_failures": len(rows),
        "reasons": Counter(re.sub(r"only \d+ ", "only N ", reason)
                           for reasons in failures.values() for reason in reasons),
        "failures": failures,
        "review_queue": review_queue(failures, notes, ids),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, ensure_ascii=False, sort_keys=True))
