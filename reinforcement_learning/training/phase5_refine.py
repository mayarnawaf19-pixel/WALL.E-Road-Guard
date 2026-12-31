"""Fine-tune the Phase 4 policy without overwriting the original checkpoint."""
from pathlib import Path

from stable_baselines3 import DQN

from environments.road_env import RoadEnv
from evaluation.phase5 import drive, policies, road, save, summarize


def main():
    path = Path("models/phase5_refined.zip")
    if path.exists():
        raise FileExistsError(path)
    original = policies()["trained"]
    # The saved policy has no replay data. Warm up a new buffer before updates.
    model = DQN.load("models/phase4.zip", env=RoadEnv(), device="cpu",
                     learning_rate=0.0001, exploration_initial_eps=0.1,
                     exploration_final_eps=0.05, seed=73)
    model.learn(20_000)
    model.save(path)
    candidate = DQN.load(path, device="cpu")
    rows = []
    for scenario in ("standard", "varied"):
        for name, agent in (("phase4", original), ("refined", candidate)):
            results = [drive(agent, road(s, scenario == "varied"), s)[0]
                       for s in range(40000, 41000)]
            rows.append(dict(scenario=scenario, agent=name, **summarize(results)))
            print(rows[-1], flush=True)
    save("results/metrics/phase5_refined.csv", rows)


if __name__ == "__main__":
    main()
