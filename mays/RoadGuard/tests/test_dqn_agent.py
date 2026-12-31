import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np
from stable_baselines3 import DQN

from agents.dqn_agent import build_agent, choose_action, q_values
from environments.road_env import Action, RoadEnv


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.env = RoadEnv()
        self.agent = build_agent(self.env)
        self.obs, _ = self.env.reset(seed=7)

    def test_greedy_rollout_without_training(self):
        while not self.env.done:
            values = q_values(self.agent, self.obs)
            self.assertEqual(values.shape, (4,))
            self.assertTrue(np.isfinite(values).all())
            action = choose_action(self.agent, self.obs)
            self.assertEqual(action, Action(values.argmax()))
            self.obs, *_ = self.env.step(action)
        self.assertEqual(self.agent.num_timesteps, 0)
        self.assertEqual(self.agent.replay_buffer.size(), 0)

    def test_seed_reproduces_initial_values(self):
        other = build_agent(RoadEnv())
        np.testing.assert_allclose(q_values(self.agent, self.obs),
                                   q_values(other, self.obs))

    def test_save_load(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "agent.zip"
            self.agent.save(path)
            restored = DQN.load(path, device="cpu")
            np.testing.assert_allclose(q_values(self.agent, self.obs),
                                       q_values(restored, self.obs))

    def test_reject_incomplete_input(self):
        with self.assertRaises(ValueError):
            q_values(self.agent, self.obs[:-1])
