"""Greedy policy comparison on identical seeded roads."""
from collections import Counter

import numpy as np

from agents.dqn_agent import choose_action
from environments.road_env import RoadEnv


def benchmark(model, seeds=range(10000, 10100)):
    env = RoadEnv()
    outcomes = Counter()
    returns = []
    for seed in seeds:
        obs, _ = env.reset(seed=seed)
        total = 0
        while not env.done:
            obs, reward, _, _, info = env.step(choose_action(model, obs))
            total += reward
        outcomes[info["event"]] += 1
        returns.append(total)
    env.close()
    return dict(mean_return=round(float(np.mean(returns)), 3),
                **{key: outcomes[key] for key in
                   ("finish", "pothole", "obstacle", "off_road", "timeout")})
