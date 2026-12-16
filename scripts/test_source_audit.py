import json
import tempfile
import unittest
from pathlib import Path

from source_audit import INVENTORY, observations
from remediation_inventory import snapshot, update
from fetch_transcript import parse_vtt, write_output
from source_index_db import normalize_source_record


class InventoryTests(unittest.TestCase):
    def test_drift_and_repeatable_rebuild(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "inventory.json"
            target.write_text(json.dumps(snapshot({}, "2026-01-01", root)))
            (root / "sample.md").write_text("## Lectura inicial\nUno dos tres\n## Tema\nCuatro\n")
            findings = {"sample.md": [
                "only 4 substantive prose words (minimum 300)",
                "needs a Mapa de la enseñanza de Eric traceability section",
            ]}
            with self.assertRaisesRegex(SystemExit, "Stale"):
                update(findings, False, target, root)
            update(findings, True, target, root)
            rebuilt = target.read_bytes()
            self.assertEqual(json.loads(rebuilt)["notes"], [{
                "path": "sample.md",
                "substantive_words": 4,
                "thematic_sections": ["tema"],
                "issues": ["under_300_substantive_words", "missing_eric_map"],
            }])
            update(findings, False, target, root)
            update(findings, True, target, root)
            self.assertEqual(target.read_bytes(), rebuilt)
            with self.assertRaisesRegex(ValueError, "Unrecognized"):
                update({"sample.md": ["unknown"]}, True, target, root)
            self.assertEqual(target.read_bytes(), rebuilt)
            update({}, True, target, root)
            self.assertEqual(json.loads(target.read_bytes())["notes"], [])

    def test_private_heading_is_not_published(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "sample.md").write_text("## private/transcripts/example")
            with self.assertRaisesRegex(ValueError, "private"):
                snapshot({"sample.md": ["exposes a private transcript path"]}, "2026-01-01", root)


class CaptionTests(unittest.TestCase):
    def test_public_evidence_is_distinct_from_coverage(self):
        checks = observations({v["id"] for v in json.loads(INVENTORY.read_text())["videos"]})
        self.assertEqual(checks["Sdnjwi67bxY"]["availability"], "private")
        self.assertEqual(checks["DgWLnsUmDcM"]["availability"], "no_captions_observed")
        for key in ("mjo6EdF3RPs", "hXBq_VelTJc", "p7Tu9dJAgN0"):
            row = checks[key]["observation"]
            self.assertEqual(row["kind"], "asr")
            self.assertLess(abs(row["length_seconds"] * 1000 - row["final_cue_end_ms"]), 2000)
        with self.assertRaises(ValueError):
            observations(set())

    def test_review_queue_preserves_findings_and_distinguishes_shared_ids(self):
        from source_audit import review_queue

        rows = review_queue({"b": ["short"], "a": ["map", "length"]},
                            {"shared": ["a", "other"], "outside": ["a", "a"]}, {"shared"})
        self.assertEqual(rows, [
            {"note": "a", "findings": ["length", "map"], "registered_ids": ["shared"],
             "other_ids": ["outside"], "shared_ids": ["shared"]},
            {"note": "b", "findings": ["short"], "registered_ids": [],
             "other_ids": [], "shared_ids": []},
        ])

    def test_cue_alignment(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.vtt"
            path.write_text("""WEBVTT
Language: es

NOTE editorial comment
not source

cue-1
01:02.500 --> 01:04.000 align:start
<c>יהוה</c> &amp; Torá
613

00:01:04.100 --> 00:01:05.300
613

00:01:06.000 --> 00:01:07.000
613

00:01:09.000 --> 00:01:08.000
invalid
""")
            lines = parse_vtt(path)
            self.assertEqual(lines, ["[00:01:02] יהוה & Torá 613", "[00:01:04] 613", "[00:01:06] 613"])
            write_output(path, lines, {"id": "example", "transcript_provider": "yt-dlp-vtt"})
            self.assertIn("transcript_provider: yt-dlp-vtt", path.read_text())
            record, segments = normalize_source_record(path, path.read_text())
            self.assertEqual(record["external_id"], "example")
            self.assertEqual([s["start_seconds"] for s in segments], [62, 64, 66])


if __name__ == "__main__":
    unittest.main()
