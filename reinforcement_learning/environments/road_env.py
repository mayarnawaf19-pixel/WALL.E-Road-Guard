"""Three-lane Gymnasium road. Distances are in simulation units."""
from dataclasses import dataclass
from enum import IntEnum

import gymnasium as gym
import numpy as np


class Action(IntEnum):
    FORWARD = 0
    LEFT = 1
    RIGHT = 2
    SLOW = 3


@dataclass(frozen=True)
class Hazard:
    lane: int
    y: float
    kind: str = "pothole"
    size: float = 0.5
    severity: float = 0.5

    def __post_init__(self):
        if self.lane not in range(3) or self.kind not in ("pothole", "obstacle"):
            raise ValueError("Invalid lane or hazard type")
        if not (0 < self.size <= 1 and 0 <= self.severity <= 1):
            raise ValueError("Invalid size or severity")


class RoadEnv(gym.Env):
    """One unit per lane. A lane change takes two ticks, even at low speed."""

    length = 40
    lookahead = 12
    car_width = 0.4
    car_length = 0.8

    def __init__(self, max_steps=60):
        super().__init__()
        self.max_steps = max_steps
        self.action_space = gym.spaces.Discrete(4)
        # x, speed, target lane, remaining road and time, then 5 values per lane.
        self.observation_space = gym.spaces.Box(0, 1, (20,), dtype=np.float32)

    def _generate(self):
        # One hazard per row, eight ticks apart at full speed.
        rng = self.np_random
        return tuple(
            Hazard(int(rng.integers(3)), y,
                   str(rng.choice(["pothole", "obstacle"])),
                   float(rng.uniform(0.3, 0.9)), float(rng.random()))
            for y in range(6, self.length, 8)
        )

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        options = options or {}
        self.hazards = (tuple(options["hazards"]) if "hazards" in options
                        else self._generate())
        if any(not 1 <= h.y <= self.length - 1 for h in self.hazards):
            raise ValueError("Keep start and finish clear")
        self.x = self.target = 1
        self.y = 0.0
        self.speed = 1.0
        self.steps = 0
        self.done = False
        return self._observe(), {"event": "start", "passed": 0}

    def _gap(self, h):
        return h.y - self.y - (h.size + self.car_length) / 2

    def _observe(self):
        values = [self.x / 2, self.speed, self.target / 2,
                  1 - self.y / self.length, 1 - self.steps / self.max_steps]
        for lane in range(3):
            visible = (h for h in self.hazards if h.lane == lane
                       and self._gap(h) <= self.lookahead
                       and self._gap(h) + h.size + self.car_length >= 0)
            h = min(visible, key=lambda item: item.y, default=None)
            if h is None:
                values.extend([0, 1, 0, 0, 0])
            else:
                values.extend([1, max(0, self._gap(h)) / self.lookahead,
                               h.size, h.severity, h.kind == "obstacle"])
        return np.array(values, dtype=np.float32)

    def _touches(self, h, dx):
        """Check lateral overlap during the interval of longitudinal overlap."""
        start = max(0, self._gap(h) / self.speed)
        end = min(1, (self._gap(h) + h.size + self.car_length) / self.speed)
        if start > end:
            return False
        left, right = sorted((self.x + dx * start, self.x + dx * end))
        margin = (self.car_width + h.size) / 2
        return left - margin <= h.lane <= right + margin

    def step(self, action):
        if self.done:
            raise gym.error.ResetNeeded("Call reset() before starting another trip")
        if not self.action_space.contains(action):
            raise ValueError("Unknown action")
        self.steps += 1
        steering = self.x == self.target and action in (Action.LEFT, Action.RIGHT)
        if steering:
            self.target += -1 if action == Action.LEFT else 1
        dx = (self.target - self.x) * 0.5 if steering else self.target - self.x
        self.speed = 0.5 if action == Action.SLOW else 1.0
        hit = next((h for h in self.hazards if self._touches(h, dx)), None)
        passed = sum(0 <= self._gap(h) + h.size + self.car_length < self.speed
                     for h in self.hazards)
        self.x += dx
        previous = self.y
        self.y = min(self.length, self.y + self.speed)
        event = "driving"
        reward = self.y - previous - 0.05 - 0.2 * steering
        if self.target not in range(3):
            self.target = self.x = min(2, max(0, self.target))
            event, reward, passed = "off_road", -100.0, 0
        elif hit:
            event, passed = hit.kind, 0
            reward = -100.0 if event == "obstacle" else -30 - 40 * hit.severity
        else:
            reward += 10 * passed
            if self.y == self.length:
                event = "finish"
                reward += 50
        terminated = event != "driving"
        truncated = not terminated and self.steps >= self.max_steps
        if truncated:
            event = "timeout"
        self.done = terminated or truncated
        return self._observe(), float(reward), terminated, truncated, {
            "event": event, "passed": passed
        }
