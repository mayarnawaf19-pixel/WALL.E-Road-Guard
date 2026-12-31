"""Build and inspect a DQN for a single RoadEnv observation."""
import numpy as np
import torch
from stable_baselines3 import DQN

from environments.road_env import Action, RoadEnv


def build_agent(env: RoadEnv, seed: int = 42) -> DQN:
    """Initialize a reproducible CPU agent without running training."""
    return DQN(
        "MlpPolicy",
        env,
        policy_kwargs={"net_arch": [64, 64]},
        learning_rate=0.001,
        buffer_size=20_000,
        learning_starts=1_000,
        batch_size=64,
        gamma=0.99,
        train_freq=4,
        gradient_steps=1,
        target_update_interval=500,
        exploration_initial_eps=1.0,
        exploration_final_eps=0.05,
        exploration_fraction=0.3,
        seed=seed,
        device="cpu",
    )


@torch.no_grad()
def q_values(model: DQN, observation: np.ndarray) -> np.ndarray:
    """Return one Q estimate per action in Action enum order."""
    if not model.observation_space.contains(observation):
        raise ValueError("Expected one normalized RoadEnv observation")
    tensor, _ = model.policy.obs_to_tensor(observation)
    return model.q_net(tensor)[0].cpu().numpy()


def choose_action(model: DQN, observation: np.ndarray) -> Action:
    """Use the greedy policy for simulation, without exploration."""
    action, _ = model.predict(observation, deterministic=True)
    return Action(action.item())
