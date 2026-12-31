"""Webots-independent adapter. One connection per simulation session."""
import math
import re
from pathlib import Path
from time import monotonic

ACTIONS = ("FORWARD", "LEFT", "RIGHT", "SLOW")


def encode(values):
    x = tuple(map(float, values))
    if len(x) != 20 or not all(0 <= v <= 1 for v in x):
        raise ValueError("Expected 20 finite normalized values")
    return (",".join(format(v, ".9g") for v in x) + "\n").encode("ascii")


class Local:
    """Python standard library preview using the exported weights."""
    def __init__(self):
        src = Path(__file__).parent / "deployment/esp32/model_weights.h"
        arrays = re.findall(r"\[\]\s*=\s*\{([^}]+)\}", src.read_text())
        self.params = [[float(v.strip().rstrip("f")) for v in a.split(",") if v.strip()]
                       for a in arrays]
        if list(map(len, self.params)) != [1280,64,4096,64,256,4]:
            raise ValueError("Unexpected model_weights.h")

    def predict(self, values):
        x = list(map(float, encode(values).split(b",")))
        for i in (0, 2, 4):
            w, bias = self.params[i:i+2]
            n = len(x)
            y = [b + sum(a*c for a,c in zip(x,w[j*n:(j+1)*n]))
                 for j,b in enumerate(bias)]
            x = [max(0,v) for v in y] if i < 4 else y
        return max(range(4), key=x.__getitem__), x, None


def parse(line):
    fields = line.decode("ascii").split()
    if (not line.endswith(b"\n") or len(fields) != 10 or fields[0] != "ACTION"
            or fields[3] != "Q" or fields[8] != "US"):
        raise ValueError(f"Unexpected board response: {line!r}")
    action = int(fields[1])
    q = list(map(float, fields[4:8]))
    us = int(fields[9])
    if (action not in range(4) or ACTIONS[action] != fields[2] or us < 0
            or not all(map(math.isfinite,q)) or max(q)-q[action] > 0.00002):
        raise ValueError("Inconsistent board response")
    return action, q, us


class Board:
    def __init__(self, port):
        import serial
        self.link = serial.Serial(port, 115200, timeout=0.25, write_timeout=1)
        try:
            deadline = monotonic()+12
            while monotonic() < deadline:
                msg = self.link.readline().strip()
                if msg == b"SELFTEST OK":
                    self.link.timeout = 1
                    return
                if msg == b"SELFTEST FAILED":
                    raise RuntimeError("Board self-test failed")
            raise TimeoutError("No startup message. Retry and press EN after opening.")
        except Exception:
            self.close()
            raise

    def predict(self, values):
        packet = encode(values)
        try:
            if self.link.write(packet) != len(packet):
                raise IOError("Incomplete write")
            return parse(self.link.readline())
        except Exception:
            self.close()
            raise

    def close(self):
        self.link.close()
