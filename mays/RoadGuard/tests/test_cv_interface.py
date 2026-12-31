import json
from pathlib import Path
import unittest

import numpy as np

from environments.road_env import RoadEnv
from integration.cv_interface import observation


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        self.frame = json.loads(Path("integration/mock_frame.json").read_text("utf-8-sig"))

    def test_matches_training(self):
        env = RoadEnv()
        for seed in range(50):
            obs, _ = env.reset(seed=seed)
            while not env.done:
                frame = dict(units="simulation",
                             vehicle=dict(x=env.x, y=env.y, target_lane=env.target,
                                          speed=env.speed, step=env.steps),
                             detections=[dict(type=h.kind, lane=h.lane, distance=h.y-env.y,
                                              width=h.size, length=h.size, severity=h.severity,
                                              confidence=1) for h in reversed(env.hazards)])
                np.testing.assert_array_equal(observation(frame), obs)
                obs, *_ = env.step([1, 3, 2, 0][env.steps % 4])

    def test_nearest(self):
        item = self.frame["detections"][0]
        self.frame["detections"].insert(0, dict(item, distance=10, severity=1))
        np.testing.assert_allclose(observation(self.frame)[10:15], [1, 5.2/12, .8, .5, 0])

    def test_empty_and_missing(self):
        self.frame["detections"] = []
        np.testing.assert_equal(observation(self.frame)[5:], [0, 1, 0, 0, 0]*3)
        del self.frame["detections"]
        with self.assertRaises(ValueError):
            observation(self.frame)

    def test_invalid(self):
        for key, value in [("confidence", 2), ("distance", float("nan")),
                           ("lane", -1), ("type", "unknown"), ("width", 0)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                observation(dict(self.frame, detections=[dict(self.frame["detections"][0],
                                                             **{key: value})]))
