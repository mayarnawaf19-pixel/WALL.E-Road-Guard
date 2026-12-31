import unittest

import numpy as np
from stable_baselines3.common.env_checker import check_env

from environments.road_env import Action, Hazard, RoadEnv


class RoadTests(unittest.TestCase):
    def setUp(self):
        self.env = RoadEnv()

    def start(self, *hazards):
        return self.env.reset(options={"hazards": hazards})[0]

    def test_api(self):
        check_env(self.env)

    def test_seed(self):
        self.env.reset(seed=42)
        hazards = self.env.hazards
        self.env.reset(seed=42)
        self.assertEqual(hazards, self.env.hazards)

    def test_nearest(self):
        obs = self.start(Hazard(1, 5), Hazard(1, 2, "obstacle", 0.8, 1))
        np.testing.assert_allclose(obs[10:15], [1, 0.1, 0.8, 1, 1])

    def test_collision_during_turn(self):
        self.start(Hazard(1, 1, size=0.2, severity=1))
        _, reward, end, _, info = self.env.step(Action.LEFT)
        self.assertTrue(end)
        self.assertEqual((reward, info["event"]), (-70, "pothole"))

    def test_obstacle(self):
        self.start(Hazard(1, 1, "obstacle"))
        self.assertEqual(self.env.step(0)[1:4], (-100, True, False))

    def test_turn_and_boundary(self):
        self.start()
        self.env.step(Action.LEFT)
        self.assertEqual(self.env.x, 0.5)
        self.env.step(Action.RIGHT)
        self.assertEqual(self.env.x, 0)
        self.assertEqual(self.env.step(Action.LEFT)[4]["event"], "off_road")

    def test_timeout(self):
        self.start()
        for _ in range(60):
            result = self.env.step(Action.SLOW)
        self.assertEqual(result[2:4], (False, True))
        self.assertEqual(self.env.y, 30)

    def test_pass_once_and_finish(self):
        self.start(Hazard(1, 6))
        passed = 0
        while not self.env.done:
            _, _, _, _, info = self.env.step(0 if self.env.steps else 2)
            passed += info["passed"]
        self.assertEqual((passed, info["event"]), (1, "finish"))

    def test_random_rollouts(self):
        self.env.action_space.seed(3)
        for seed in range(100):
            self.env.reset(seed=seed)
            while not self.env.done:
                obs, *_ = self.env.step(self.env.action_space.sample())
                self.assertTrue(self.env.observation_space.contains(obs))

