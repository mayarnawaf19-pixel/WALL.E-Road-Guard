"""Mays's Phase 4 DQN, run from its exported weights (no extra libraries)."""
import os, re
import numpy as np

ACTIONS = ("FORWARD", "LEFT", "RIGHT", "SLOW")
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_weights.h")).read()
_p = [np.array([float(v.strip().rstrip("f")) for v in a.split(",") if v.strip()], np.float32)
      for a in re.findall(r"\[\]\s*=\s*\{([^}]+)\}", _src)]
assert [len(a) for a in _p] == [1280, 64, 4096, 64, 256, 4], "unexpected model_weights.h"

def predict(obs):
    x = np.asarray(obs, np.float32)
    for i in (0, 2, 4):
        x = _p[i].reshape(len(_p[i + 1]), len(x)) @ x + _p[i + 1]
        if i < 4:
            x = np.maximum(x, 0)
    return int(np.argmax(x))
