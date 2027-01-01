import unittest
from timing import align


class Timing(unittest.TestCase):
    def test_measured_cues(self):
        cues = [{"dur": d} for d in [3.4, 1.2, 2.0]]
        layers, phrases = [{} for _ in range(4)], [{} for _ in cues]
        cuts = align(cues, layers, phrases, [0, 2, 6, 9])
        self.assertEqual(cuts[-1], 9)
        for i, phrase in enumerate(phrases):
            self.assertLess(phrase["end"], cuts[i+1])
            self.assertEqual(phrase["start"], layers[i+1]["at"])
            self.assertEqual(cuts[i] * 24, round(cuts[i] * 24))

    def test_never_truncate(self):
        with self.assertRaises(ValueError):
            align([{"dur": 4}], [{}, {}], [{}], [0, 3])

    def test_complete_pilot(self):
        import json
        from pathlib import Path
        briefs = json.loads(Path(__file__).with_name("briefs.json").read_text())
        for brief in briefs:
            lines = [{"dur": d} for d in [2.4, 2.5, 2.9, 2.2, 2.7, 2.5, 2.0, 2.9, 2.5, 1.7]]
            captions = [{} for _ in lines]
            cuts = align(lines, [{} for _ in range(11)], captions, brief["cuts"])
            self.assertEqual(cuts[-1], brief["cuts"][-1])
            self.assertGreaterEqual(cuts[-1]-captions[-1]["end"], 2)
            self.assertTrue(all(2 <= b-a <= 4 for a, b in zip(cuts, cuts[1:])))
