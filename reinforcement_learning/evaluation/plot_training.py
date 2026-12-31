"""Plot rolling training returns and completion rates from SB3 Monitor."""
import csv
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure


def plot_training(log, name):
    with open(log) as file:
        next(file)  # Monitor metadata
        rows = list(csv.DictReader(file))
    steps = np.cumsum([int(row["l"]) for row in rows])
    returns = [float(row["r"]) for row in rows]
    finish = [100 * (row["event"] == "finish") for row in rows]
    window = min(100, len(rows))
    fig = Figure(figsize=(9, 6), layout="constrained")
    axes = fig.subplots(2, sharex=True)
    fig.suptitle(f"DQN training | rolling mean over {window} episodes")
    for ax, series, label, color in zip(axes, [returns, finish],
            ["Episode return", "Finished (%)"], ["#13508c", "#008477"]):
        mean = np.convolve(series, np.ones(window) / window, mode="valid")
        ax.plot(steps[window-1:], mean, color=color)
        ax.grid(alpha=0.2)
        ax.set_ylabel(label)
    axes[1].set_ylim(0, 101)
    axes[1].set_xlabel("Training steps (including exploration)")
    with Path(f"results/plots/{name}.png").open("xb") as file:
        fig.savefig(file, format="png", dpi=140)
