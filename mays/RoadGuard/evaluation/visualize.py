"""Run python -m evaluation.visualize from the project root."""
import argparse

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle

from environments.road_env import Action, Hazard, RoadEnv


def trip(mode, seed):
    env = RoadEnv()
    options = None if mode == "random" else {"hazards": [
        Hazard(1, 6, size=0.8), Hazard(0, 14, "obstacle"),
        Hazard(1, 22), Hazard(2, 30, "obstacle"), Hazard(0, 38)]}
    env.reset(seed=seed, options=options)
    env.action_space.seed(seed)
    frames = [(env.x, env.y, "START", 0.0)]
    moves = {2: Action.LEFT, 10: Action.RIGHT, 18: Action.RIGHT, 26: Action.LEFT}
    while not env.done:
        action = Action.FORWARD
        if mode == "scripted":
            action = moves.get(env.steps, action)
        elif mode == "random":
            action = Action(env.action_space.sample())
        _, reward, _, _, info = env.step(action)
        frames.append((env.x, env.y, action.name, reward))
    print(f"{mode}: {info['event']} | steps={env.steps} | "
          f"return={sum(f[3] for f in frames):.2f}")
    return env, frames, info["event"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--random", action="store_true")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--save", help="Save final paths as a PNG instead of animating")
    args = parser.parse_args()
    modes = ["random"] if args.random else ["straight", "scripted"]
    fig, axes = plt.subplots(1, len(modes), figsize=(4 * len(modes), 8),
                             squeeze=False, layout="constrained")
    panels = []
    for ax, mode in zip(axes[0], modes):
        env, frames, event = trip(mode, args.seed)
        ax.set(xlim=(-0.5, 2.5), ylim=(-1, env.length + 1), ylabel="Distance")
        ax.set_xticks(range(3), ["Left", "Center", "Right"])
        ax.set_facecolor("#243447")
        for x in (0.5, 1.5):
            ax.axvline(x, ls="--", color="white", alpha=0.6)
        for h in env.hazards:
            color = "#ffae42" if h.kind == "pothole" else "#ff5468"
            ax.add_patch(Rectangle((h.lane-h.size/2, h.y-h.size/2),
                                   h.size, h.size, color=color))
        trail, = ax.plot([], [], color="#55e6d1", lw=2)
        car = Rectangle((0, 0), env.car_width, env.car_length, color="white")
        ax.add_patch(car)
        panels.append((ax, mode, frames, event, trail, car))
    fig.suptitle("Orange = pothole   /   Red = obstacle")

    def draw(i):
        for ax, mode, frames, event, trail, car in panels:
            j = min(i, len(frames)-1)
            x, y, action, reward = frames[j]
            trail.set_data(*list(zip(*frames[:j+1]))[:2])
            car.set_xy((x-car.get_width()/2, y-car.get_height()/2))
            label = event if j == len(frames)-1 else action
            ax.set_title(f"{mode.title()} | {label}\nStep {j}   Reward {reward:+.2f}")

    count = max(len(panel[2]) for panel in panels)
    if args.save:
        draw(count-1)
        fig.savefig(args.save, dpi=140)
    else:
        animation = FuncAnimation(fig, draw, frames=count, interval=300, repeat=False)
        plt.show()


if __name__ == "__main__":
    main()
