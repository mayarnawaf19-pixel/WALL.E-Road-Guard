"""Run python -m evaluation.inspect_dqn to inspect one untrained decision."""
from agents.dqn_agent import build_agent, choose_action, q_values
from environments.road_env import Action, Hazard, RoadEnv


def main():
    env = RoadEnv()
    agent = build_agent(env)
    obs, _ = env.reset(options={"hazards": [Hazard(1, 6, size=0.8)]})
    print("UNTRAINED DQN | center lane, pothole at y=6")
    print("Observation:", obs)
    for action, value in zip(Action, q_values(agent, obs)):
        print(f"{action.name:8} Q = {value:+.5f}")
    selected = choose_action(agent, obs)
    _, reward, _, _, info = env.step(selected)
    print(f"Decision: {selected.name} | reward={reward:+.2f} | {info['event']}")
    print(f"Training steps: {agent.num_timesteps}")
    env.close()


if __name__ == "__main__":
    main()
