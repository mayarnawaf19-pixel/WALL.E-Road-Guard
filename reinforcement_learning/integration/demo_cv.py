"""Run from project root with python -m integration.demo_cv."""
import json
from pathlib import Path

from stable_baselines3 import DQN

from agents.dqn_agent import choose_action
from integration.cv_interface import observation


def main():
    sample = Path(__file__).with_name("mock_frame.json")
    frame = json.loads(sample.read_text(encoding="utf-8-sig"))
    obs = observation(frame)
    model = DQN.load("models/phase4.zip", device="cpu")
    print("Mock observation:", obs)
    print("Simulated decision:", choose_action(model, obs).name)


if __name__ == "__main__":
    main()
