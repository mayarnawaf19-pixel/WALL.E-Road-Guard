import base64, csv, io, json, math, os, threading, time
from controller import Robot
import rl_policy

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data")
os.makedirs(DATA, exist_ok=True)

robot = Robot()
step = int(robot.getBasicTimeStep())

def device(name):
    d = robot.getDevice(name)
    d.enable(step)
    return d

camera, gps, imu = device("camera"), device("gps"), device("inertial unit")
camera.recognitionEnable(step)

# YOLO is used only if best.pt is next to this file
model = None
weights = os.path.join(HERE, "best.pt")
if os.path.exists(weights):
    import numpy as np
    from ultralytics import YOLO
    model = YOLO(weights)
print("Detection:", "YOLO" if model else "Webots recognition (simulated)")

def detect():
    """Return a list of (type, confidence, box); box is normalised or None."""
    if model:
        img = np.frombuffer(camera.getImage(), np.uint8).reshape(480, 640, 4)[:, :, :3]
        r = model(img.copy(), conf=0.6, verbose=False)[0]
        return [(r.names[int(b.cls)], round(float(b.conf), 2), [float(v) for v in b.xywhn[0]]) for b in r.boxes]
    return [(o.getModel(), "", None) for o in camera.getRecognitionObjects()
            if o.getModel() in ("pothole", "manhole") and o.getPosition()[0] < 4]

# live feed for Mayar's HTML dashboard (ws://localhost:8765)
clients = set()
try:
    from PIL import Image
    from websockets.sync.server import serve

    def handle(ws):
        clients.add(ws)
        try:
            for _ in ws:
                pass
        finally:
            clients.discard(ws)

    server = serve(handle, "localhost", 8765)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print("Dashboard server on ws://localhost:8765")
except Exception as e:
    print("Dashboard server not started:", e)

def send(boxes, vehicle):
    if not clients:
        return
    img = Image.frombuffer("RGB", (640, 480), camera.getImage(), "raw", "BGRX", 0, 1)
    buf = io.BytesIO()
    # crop to 16:9, as the dashboard expects
    img.crop((0, 60, 640, 420)).save(buf, "JPEG", quality=70)
    dets = []
    for ident, kind, conf, (x, y, w, h) in boxes:
        dets.append({"id": ident, "class_id": 0 if kind == "pothole" else 1, "confidence": conf,
                     "bbox": {"x_center": x, "y_center": (y * 480 - 60) / 360, "width": w, "height": h * 480 / 360},
                     "vehicle": vehicle})
    msg = json.dumps({"type": "frame", "detections": dets,
                      "image": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()})
    for ws in list(clients):
        try:
            ws.send(msg)
            ws.send(json.dumps({"type": "telemetry", "vehicle": vehicle}))
        except Exception:
            clients.discard(ws)

motors = {s: [robot.getDevice(f"{p} {s} wheel") for p in ("front", "back")] for s in ("left", "right")}
for m in motors["left"] + motors["right"]:
    m.setPosition(float("inf"))
    m.setVelocity(0)

def drive(l, r):
    for side, v in (("left", l), ("right", r)):
        for m in motors[side]:
            m.setVelocity(max(-6, min(6, v)))

csv_path = os.path.join(DATA, "detections.csv")
with open(csv_path, "w", newline="") as f:
    csv.writer(f).writerow(["time", "type", "confidence", "source", "lat", "lon", "image"])

# --- Reinforcement Learning (Mays's DQN) ------------------------------------
# Training road: 3 lanes, 1 unit per lane, 40 units long.
# Here: lane width 2 m, 1 unit of progress = 2 m, road starts at x = -40.
START_X, UNIT, LANE_W = -40.0, 2.0, 2.0
hazards = []                      # [world_x, lane, kind]
lx, target_lane, ticks, speed_units, next_tick = 1.0, 1, 0, 1.0, 0.0
action_name = "FORWARD"

def remember_hazards(x, y, yaw):
    """Hazard positions come from Webots recognition (simulated perception)."""
    for o in camera.getRecognitionObjects():
        kind = o.getModel()
        if kind not in ("pothole", "obstacle"):
            continue              # manholes are not hazards for this model
        p = o.getPosition()
        fx, fy = p[0] + 0.25, p[1]
        wx = x + fx * math.cos(yaw) - fy * math.sin(yaw)
        wy = y + fx * math.sin(yaw) + fy * math.cos(yaw)
        row = max(0, min(2, round(1 - wy / LANE_W)))
        if not any(h[1] == row and abs(h[0] - wx) < 4 for h in hazards):
            hazards.append([wx, row, kind])

def observation(progress):
    obs = [lx / 2, speed_units, target_lane / 2,
           max(0.0, 1 - progress / 40), max(0.0, 1 - ticks / 60)]
    for row in range(3):
        best = None
        for wx, r, kind in hazards:
            size = 0.7 if kind == "pothole" else 0.6
            gap = (wx - START_X) / UNIT - progress - (size + 0.8) / 2
            if r == row and gap <= 12 and gap + size + 0.8 >= 0 and (best is None or gap < best[0]):
                best = (gap, size, kind)
        obs += [0, 1, 0, 0, 0] if best is None else \
               [1, max(0, best[0]) / 12, best[1], 0.5, float(best[2] == "obstacle")]
    return obs

def locate(box, x, y, yaw):
    """Estimate where a YOLO box is on the ground. Returns (distance ahead, x, y)."""
    t = math.tan(0.6)                      # half of the 1.2 rad camera field of view
    left = (0.5 - box[0]) * 2 * t
    down = (box[1] - 0.5) * 2 * t * 0.75
    ahead = math.cos(0.4) - down * math.sin(0.4)    # camera is tilted 0.4 rad down
    drop = math.sin(0.4) + down * math.cos(0.4)
    if drop <= 0.05:
        return None
    k = 0.9 / drop                         # camera is about 0.9 m above the road
    fx, fy = 0.25 + k * ahead, k * left
    return (fx, x + fx * math.cos(yaw) - fy * math.sin(yaw),
            y + fx * math.sin(yaw) + fy * math.cos(yaw))

found, count = [], 0
pending, stop_left = [], 0         # potholes to stop at, and steps left in the current stop
STOP_STEPS = int(2000 / step)      # stop for 2 simulated seconds

while robot.step(step) != -1:
    count += 1
    x, y, _ = gps.getValues()
    if not (math.isfinite(x) and math.isfinite(y)):
        continue
    yaw = imu.getRollPitchYaw()[2]
    # simulated coordinates: metres mapped around a point in Amman
    lat, lon = 31.95 + y / 111320, 35.91 + x / 94500
    if count % 5 == 0:
        remember_hazards(x, y, yaw)

    progress = (x - START_X) / UNIT
    if progress >= next_tick and count > 10 and x < 37:
        remember_hazards(x, y, yaw)
        action = rl_policy.predict(observation(progress))
        action_name = rl_policy.ACTIONS[action]
        steering = lx == target_lane and action in (1, 2)
        if steering:
            target_lane = max(0, min(2, target_lane + (-1 if action == 1 else 1)))
            lx += (target_lane - lx) * 0.5
        else:
            lx = float(target_lane)
        speed_units = 0.5 if action == 3 else 1.0
        ticks += 1
        next_tick = progress + speed_units
        if action:
            print("RL:", action_name, "lane", target_lane, "x", round(x, 1))

    lane_y = (1 - target_lane) * LANE_W
    heading = max(-1.0, min(1.0, 1.2 * (lane_y - y)))
    turn = 6 * (heading - yaw)
    speed = 0 if x > 37 else (3.5 if speed_units < 1 or abs(lane_y - y) > 0.6 else 5.5)

    # stop near each new pothole and report its position, then carry on
    for hole in list(pending):
        if hole[0] - x < 2.5:
            pending.remove(hole)
            stop_left = STOP_STEPS
            print("STOP: pothole GPS", round(31.95 + hole[1] / 111320, 6), round(35.91 + hole[0] / 94500, 6))
    if stop_left:
        stop_left -= 1
        speed = 0
    drive(speed - turn if speed else 0, speed + turn if speed else 0)

    if count % 10:
        continue
    boxes = []
    for kind, conf, box in detect():
        hx, hy = x, y
        if box:
            spot = locate(box, x, y, yaw)
            if spot is None or spot[0] > 8:    # too far to place reliably
                continue
            _, hx, hy = spot
        ident = next((n for n, (k, a, b) in enumerate(found, 1)
                      if k == kind and math.hypot(hx - a, hy - b) < 3.5), None)
        if ident is None:
            found.append((kind, hx, hy))
            ident = len(found)
            if kind == "pothole":
                pending.append((hx, hy))
            name = f"{kind}_{ident}.png"
            camera.saveImage(os.path.join(DATA, name), 90)
            with open(csv_path, "a", newline="") as f:
                csv.writer(f).writerow([time.strftime("%H:%M:%S"), kind, conf,
                                        "YOLO" if model else "simulated",
                                        31.95 + hy / 111320, 35.91 + hx / 94500, name])
            print("Detected", kind, conf, "at", round(x, 1), round(y, 1))
        if box:
            boxes.append((ident, kind, conf, box))
    action = "stopped" if not speed else "avoiding_pothole" if abs(lane_y - y) > 0.6 else \
             "turning_left" if turn > 0.8 else "turning_right" if turn < -0.8 else "moving_forward"
    send(boxes, {"action": action, "speed_kmh": speed * 0.11 * 3.6, "position_x": x, "position_y": y})
    camera.saveImage(os.path.join(DATA, "live.png"), 80)
    with open(os.path.join(DATA, "live.json"), "w") as f:
        json.dump({"lat": lat, "lon": lon, "speed": speed * 0.11}, f)
