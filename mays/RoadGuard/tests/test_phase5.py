import unittest
from dataclasses import replace

from evaluation.phase5 import drive, road, summarize


class Phase5Tests(unittest.TestCase):
    def test_paired_roads(self):
        for seed in range(20000, 20100):
            standard = road(seed, False)
            varied = road(seed, True)
            self.assertEqual(len(varied), 5)
            for a, b in zip(standard, varied):
                self.assertEqual(a, replace(b, y=a.y))
            self.assertTrue(all(b.y-a.y >= 4 for a, b in zip(varied, varied[1:])))

    def test_repeat_random(self):
        args = (None, road(20001, False), 20001)
        self.assertEqual(drive(*args), drive(*args))

    def test_denominators(self):
        rows = [dict(event=event, reward=0, potholes_passed=n, obstacles_passed=0)
                for event, n in (("off_road", 0), ("pothole", 3))]
        result = summarize(rows)
        self.assertEqual(result["collision_pct"], 50)
        self.assertEqual(result["pothole_avoid_pct"], 75)
        self.assertEqual(result["obstacle_avoid_pct"], "")
