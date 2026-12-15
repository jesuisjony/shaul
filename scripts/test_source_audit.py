import tempfile
import unittest
from pathlib import Path

from fetch_transcript import parse_vtt, write_output
from source_index_db import normalize_source_record


class CaptionTests(unittest.TestCase):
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
