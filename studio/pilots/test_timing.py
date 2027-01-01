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
