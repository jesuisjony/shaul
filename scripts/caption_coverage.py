"""Measure the union of public caption intervals without retaining speech."""
import hashlib
import json
import sys


def coverage(pages):
    first = pages[0]
    count = first["total"]
    if type(count) is not int or count <= 0:
        raise ValueError("Invalid cue count")
    times = []
    observed = []
    for i, page in enumerate(pages, 1):
        if page["page"] != i or any(page[k] != first[k] for k in ("id", "kind", "language", "total")):
            raise ValueError("Inconsistent recording or pagination")
        observed.append(page["observed"])
        times.extend(page["times"])
    if len(times) != count:
        raise ValueError("Incomplete cue sequence")
    end = covered = overlaps = 0
    previous = -1
    gaps = []
    for start, duration in times:
        if (type(start) is not int or type(duration) is not int or start < 0
                or start < previous or duration <= 0):
            raise ValueError("Invalid cue timing")
        if start > end:
            gaps.append((end, start))
        overlaps += start < end
        covered += max(0, start + duration - max(start, end))
        end = max(end, start + duration)
        previous = start
    raw = json.dumps(times, separators=(",", ":")).encode()
    return dict(video_id=first["id"], language=first["language"], kind=first["kind"],
                observations_ms=observed, total=count, covered_ms=covered,
                last_end_ms=end, overlapping_cues=overlaps, uncovered_ms=end-covered,
                longest_gap_ms=max(gaps, key=lambda pair: pair[1]-pair[0], default=None),
                timing_sha256=hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    rows = json.load(sys.stdin)
    ids = sorted({row["id"] for row in rows})
    print(json.dumps([coverage([p for p in rows if p["id"] == key]) for key in ids], indent=2))
