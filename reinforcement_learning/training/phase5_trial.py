"""Separate training trial. Score both models using the original rewards."""
import gymnasium as gym
from pathlib import Path
from stable_baselines3 import DQN

from environments.road_env import RoadEnv
from evaluation.phase5 import drive, policies, road, save, summarize


class CollisionCost(gym.Wrapper):
    """Include an extra cost for collision only during training."""

    def step(self, action):
        obs, reward, end, limit, info = self.env.step(action)
        if info["event"] in ("obstacle", "pothole"):
            reward -= 40
        return obs, reward, end, limit, info


def main():
    path = Path("models/phase5_trial.zip")
    if path.exists():
        raise FileExistsError(path)
    original = policies()["trained"]
    trial = DQN("MlpPolicy", CollisionCost(RoadEnv()), policy_kwargs={"net_arch": [64, 64]},
                learning_rate=0.001, buffer_size=20_000, learning_starts=1000,
                batch_size=64, gamma=0.99, train_freq=4, gradient_steps=1,
                target_update_interval=500, exploration_final_eps=0.02,
                exploration_fraction=0.3, seed=42, device="cpu")
    trial.learn(50_000)
    trial.save(path)
    trial = DQN.load(path, device="cpu")
    rows = []
    for scenario in ("standard", "varied"):
        for name, model in (("phase4", original), ("trial", trial)):
            results = [drive(model, road(s, scenario == "varied"), s)[0]
                       for s in range(30000, 31000)]
            rows.append(dict(scenario=scenario, agent=name, **summarize(results)))
            print(rows[-1], flush=True)
    save("results/metrics/phase5_trial.csv", rows)


if __name__ == "__main__":
    main()
