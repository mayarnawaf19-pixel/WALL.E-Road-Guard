"""Offline mock detections to Phase 4 DQN input. No vehicle commands."""
import math

import numpy as np

from environments.road_env import RoadEnv


def number(data, key, low, high):
    value = data.get(key)
    if (type(value) not in (float, int) or not low <= value <= high
            or not math.isfinite(value)):
        raise ValueError(f"Invalid or missing {key}")
    return value


def observation(frame):
    """Read one complete frame in simulation units, with signed center offsets."""
    if not isinstance(frame, dict) or frame.get("units") != "simulation":
        raise ValueError("Expected simulation units")
    state = frame.get("vehicle")
    detections = frame.get("detections")
    if not isinstance(state, dict) or not isinstance(detections, list):
        raise ValueError("Provide vehicle and detections")
    x = number(state, "x", 0, 2)
    speed = number(state, "speed", 0.5, 1)
    target = number(state, "target_lane", 0, 2)
    y = number(state, "y", 0, RoadEnv.length)
    step = number(state, "step", 0, 60)
    if (target not in range(3) or abs(x-target) not in (0, 0.5)
            or speed not in (0.5, 1) or type(step) is not int
            or step == 60 or y == RoadEnv.length):
        raise ValueError("Expected an active RoadEnv state")
    values = [x/2, speed, target/2, 1-y/RoadEnv.length, 1-step/60]
    nearest = {}
    for item in detections:
        if not isinstance(item, dict) or item.get("type") not in ("pothole", "obstacle"):
            raise ValueError("Unknown detection type")
        lane = number(item, "lane", 0, 2)
        distance = number(item, "distance", -RoadEnv.length, RoadEnv.length)
        width = number(item, "width", 0, 1)
        length = number(item, "length", 0, 1)
        severity = number(item, "severity", 0, 1)
        number(item, "confidence", 0, 1)
        if lane not in range(3) or min(width, length) == 0:
            raise ValueError("Invalid lane or dimensions")
        size = max(width, length)
        gap = distance - (size + RoadEnv.car_length)/2
        if gap > RoadEnv.lookahead or gap + size + RoadEnv.car_length < 0:
            continue
        if lane not in nearest or distance < nearest[lane][0]:
            nearest[lane] = (distance, [1, max(0, gap)/RoadEnv.lookahead,
                                        size, severity, item["type"] == "obstacle"])
    for lane in range(3):
        values.extend(nearest.get(lane, (None, [0, 1, 0, 0, 0]))[1])
    return np.asarray(values, dtype=np.float32)
