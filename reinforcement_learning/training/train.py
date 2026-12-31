"""Train once per run name. Run from the repository root."""
import argparse
import csv
from pathlib import Path

import torch
from stable_baselines3 import DQN
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.monitor import Monitor

from agents.dqn_agent import build_agent
from environments.road_env import RoadEnv
from evaluation.benchmark import benchmark


class Progress(BaseCallback):
    def _on_step(self):
        if self.num_timesteps % 5000 == 0:
            recent = self.model.ep_info_buffer
            mean = sum(ep["r"] for ep in recent) / len(recent)
            print(f"{self.num_timesteps} steps | recent mean return {mean:.2f}", flush=True)
        return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", default="phase4")
    name = parser.parse_args().run
    if not name.isidentifier():
        parser.error("Use a simple run name such as phase4_b")
    model_path = Path(f"models/{name}.zip")
    log = Path(f"results/logs/{name}.monitor.csv")
    metrics = Path(f"results/metrics/{name}.csv")
    if any(path.exists() for path in (model_path, log, metrics)):
        parser.error("Choose a new --run name to preserve previous results")
    torch.set_num_threads(1)
    env = Monitor(RoadEnv(), str(log), info_keywords=("event",))
    model = build_agent(env)
    before = benchmark(model)
    print("Before", before, flush=True)
    model.learn(total_timesteps=50_000, callback=Progress())
    model.save(model_path)
    env.close()
    restored = DQN.load(model_path, device="cpu")
    after = benchmark(restored)
    print("After", after, flush=True)
    with metrics.open("x", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["steps", *before])
        writer.writeheader()
        writer.writerow(dict(steps=0, **before))
        writer.writerow(dict(steps=restored.num_timesteps, **after))
    from evaluation.plot_training import plot_training
    plot_training(log, name)


if __name__ == "__main__":
    main()
