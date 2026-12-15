import unittest

from caption_coverage import coverage


class Coverage(unittest.TestCase):
    def test_nested_and_overlapping_intervals(self):
        page = dict(id="a", total=4, kind="asr", language="es", page=1, observed=1,
                    times=[[0, 10], [1, 1], [5, 10]])
        second = dict(page, page=2, times=[[20, 5]])
        result = coverage([page, second])
        self.assertEqual(result["covered_ms"], 20)
        self.assertEqual(result["longest_gap_ms"], (15, 20))
        self.assertEqual(result["overlapping_cues"], 2)
        for change in (dict(page=1), dict(id="b"), dict(times=[]), dict(times=[[0, 1]]),
                       dict(times=[[20, 0]]), dict(language="en")):
            with self.assertRaises(ValueError):
                coverage([page, dict(second, **change)])


if __name__ == "__main__":
    unittest.main()
