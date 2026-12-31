"""Compile the portable C++ model and compare it with SB3 on the host."""
from io import StringIO
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
import torch
from stable_baselines3 import DQN

from environments.road_env import RoadEnv
from evaluation.phase5 import road


def main():
    torch.set_num_threads(1)
    model = DQN.load("models/phase4.zip", device="cpu")
    env = RoadEnv()
    data = []
    for seed in range(50000, 50200):
        obs, _ = env.reset(options={"hazards": road(seed, seed % 2)})
        while not env.done:
            data.append(obs)
            action, _ = model.predict(obs, deterministic=True)
            obs, *_ = env.step(action.item())
    x = np.stack(data)
    with torch.no_grad():
        expected = model.q_net(torch.from_numpy(x)).numpy()
    stream = StringIO()
    np.savetxt(stream, x, fmt="%.9g")
    with TemporaryDirectory() as temp:
        binary = Path(temp) / "verify.exe"
        subprocess.run(["g++", "-std=c++11", "-O2", "deployment/check.cpp",
                        "deployment/esp32/rl_model.cpp", "-o", str(binary)], check=True)
        output = subprocess.check_output([str(binary)], input=stream.getvalue(), text=True)
    actual = np.loadtxt(StringIO(output))
    assert actual.shape == (len(x), 5)
    error = np.abs(expected - actual[:, 1:])
    diff = np.count_nonzero(expected.argmax(1) != actual[:, 0])
    print(f"Inputs: {len(x)}, action differences: {diff}, max Q error: {error.max():.8g}")
    np.testing.assert_allclose(actual[:, 1:], expected, atol=0.0002, rtol=0.00001)
    np.testing.assert_array_equal(actual[:, 0], expected.argmax(1))


if __name__ == "__main__":
    main()
