"""Paired tests of fixed policies. Run python -m evaluation.phase5."""
import csv
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np
import torch
from stable_baselines3 import DQN

from agents.dqn_agent import build_agent, choose_action
from environments.road_env import Action, RoadEnv


def policies():
    torch.set_num_threads(1)
    return {"random": None, "untrained": build_agent(RoadEnv()),
            "trained": DQN.load("models/phase4.zip", device="cpu")}


def road(seed, varied):
    """Keep hazard attributes paired, change only longitudinal locations."""
    env = RoadEnv()
    env.reset(seed=seed)
    if not varied:
        return env.hazards
    rng = np.random.default_rng(seed + 100000)
    return tuple(replace(h, y=int(center + rng.integers(-2, 3)))
                 for h, center in zip(env.hazards, (5, 13, 21, 29, 37)))


def drive(model, hazards, seed):
    env = RoadEnv()
    env.action_space.seed(seed)
    obs, _ = env.reset(options={"hazards": hazards})
    frames = [(env.x, env.y, "START")]
    passed = 0
    total = 0
    while not env.done:
        action = (Action(env.action_space.sample()) if model is None
                  else choose_action(model, obs))
        obs, reward, _, _, info = env.step(action)
        passed += info["passed"]
        total += reward
        frames.append((env.x, env.y, action.name))
    event = info["event"]
    hit = event in ("pothole", "obstacle")
    counts = Counter(h.kind for h in hazards[:passed])
    result = dict(event=event, steps=env.steps, reward=round(total, 3),
                  potholes_passed=counts["pothole"], obstacles_passed=counts["obstacle"],
                  hit_row=passed + 1 if hit else "", last_action=action.name,
                  turning=env.x != env.target, y=env.y)
    return result, frames


def summarize(rows):
    events = Counter(r["event"] for r in rows)
    out = dict(trips=len(rows), mean_return=round(np.mean([r["reward"] for r in rows]), 3))
    for event in ("finish", "pothole", "obstacle", "off_road", "timeout"):
        out[event] = events[event]
    out["collision_pct"] = 100 * (events["pothole"] + events["obstacle"]) / len(rows)
    for kind in ("pothole", "obstacle"):
        passed = sum(r[kind + "s_passed"] for r in rows)
        resolved = passed + events[kind]
        out[kind + "_avoid_pct"] = round(100 * passed / resolved, 2) if resolved else ""
    return out


def save(path, rows):
    with Path(path).open("x", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def main():
    agents = policies()
    details, summary = [], []
    for scenario in ("standard", "varied"):
        roads = {s: road(s, scenario == "varied") for s in range(20000, 21000)}
        for label, model in agents.items():
            rows = []
            for seed, hazards in roads.items():
                result, _ = drive(model, hazards, seed)
                rows.append(dict(scenario=scenario, agent=label, seed=seed, **result))
            details.extend(rows)
            summary.append(dict(scenario=scenario, agent=label, **summarize(rows)))
            print(summary[-1], flush=True)
    save("results/metrics/phase5_trips.csv", details)
    save("results/metrics/phase5.csv", summary)


if __name__ == "__main__":
    main()
