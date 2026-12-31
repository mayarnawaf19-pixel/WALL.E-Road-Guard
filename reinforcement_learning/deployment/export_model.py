"""Export the greedy Phase 4 network only. Run from the repository root."""
from pathlib import Path

import torch
from stable_baselines3 import DQN

OUT = Path(__file__).parent / "esp32" / "model_weights.h"


def main():
    model = DQN.load("models/phase4.zip", device="cpu")
    net = model.q_net.q_net
    if [type(m) for m in net] != [torch.nn.Linear, torch.nn.ReLU,
                                  torch.nn.Linear, torch.nn.ReLU, torch.nn.Linear]:
        raise ValueError("Unexpected activation or layer sequence")
    lines = ["#pragma once", "namespace road_rl {"]
    for i, (inputs, outputs) in enumerate([(20, 64), (64, 64), (64, 4)]):
        layer = net[2*i]
        if layer.weight.shape != (outputs, inputs):
            raise ValueError("Unexpected layer dimensions")
        for prefix, tensor in (("weights", layer.weight), ("bias", layer.bias)):
            if tensor.dtype != torch.float32 or not torch.isfinite(tensor).all():
                raise ValueError("Expected finite float32 parameters")
            values = tensor.detach().flatten().tolist()
            lines.append(f"static const float {prefix}{i}[] = {{")
            for j in range(0, len(values), 8):
                lines.append("  " + ", ".join(f"{v:.8e}f" for v in values[j:j+8]) + ",")
            lines.append("};")
    lines.append("}")
    with OUT.open("x", encoding="ascii") as out:
        print(*lines, sep="\n", file=out)


if __name__ == "__main__":
    main()
