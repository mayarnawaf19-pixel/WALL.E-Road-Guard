"""Side-by-side playback of actual decisions, using the Phase 4 checkpoint."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle

from evaluation.phase5 import drive, policies, road


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20001)
    parser.add_argument("--varied", action="store_true")
    parser.add_argument("--gif", type=Path)
    args = parser.parse_args()
    if args.gif and args.gif.exists():
        parser.error("Choose a new GIF filename")
    hazards = road(args.seed, args.varied)
    fig, axes = plt.subplots(1, 3, figsize=(9, 6))
    fig.subplots_adjust(top=.80, bottom=.10, wspace=.16)
    fig.suptitle(f"Road {args.seed}   |   Orange: pothole    Red: obstacle", fontsize=14)
    panels = []
    for ax, (name, model) in zip(axes, policies().items()):
        result, frames = drive(model, hazards, args.seed)
        ax.set(xlim=(-.5, 2.5), ylim=(-1, 41), facecolor="#1f3244")
        ax.set_xticks(range(3), ["Left", "Center", "Right"])
        if ax != axes[0]:
            ax.set_yticks([])
        for x in (.5, 1.5):
            ax.axvline(x, color="white", alpha=.4, ls="--")
        for h in hazards:
            color = "#ffa93b" if h.kind == "pothole" else "#fa5067"
            ax.add_patch(Rectangle((h.lane-h.size/2, h.y-h.size/2),
                                   h.size, h.size, color=color, lw=2))
        line, = ax.plot([], [], color="#4ae6c1", lw=2)
        car, = ax.plot([], [], "ws", markersize=8)
        panels.append((ax, name, result["event"], frames, line, car))

    def draw(i):
        for ax, name, event, frames, line, car in panels:
            j = min(i, len(frames)-1)
            x, y, action = frames[j]
            line.set_data(*list(zip(*frames[:j+1]))[:2])
            car.set_data([x], [y])
            state = event.upper() if j == len(frames)-1 else action
            ax.set_title(f"{name.title()} DQN" if name != "random" else "Random")
            ax.set_title(f"{ax.get_title()}\n{j:02}   {state}", fontsize=11)

    count = max(len(p[3]) for p in panels)
    animation = FuncAnimation(fig, draw, frames=count+4, interval=200, repeat=False)
    if args.gif:
        animation.save(args.gif, writer="pillow", fps=5, dpi=90)
    else:
        plt.show()


if __name__ == "__main__":
    main()
