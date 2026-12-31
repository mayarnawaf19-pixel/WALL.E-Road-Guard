"""Teleports the robot around, saves camera images and YOLO labels automatically."""
import os, random, shutil
from controller import Supervisor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
OUT = os.path.join(ROOT, "sim_dataset")
TOTAL = 600
# same positions as in the world: (x, y)
TARGETS = [(-12, 0), (4, 2), (36, -2), (-34, 0), (-4, 0), (12, 0)]
CLASSES = {"pothole": 0, "manhole": 1}

shutil.rmtree(OUT, ignore_errors=True)
for split in ("train", "val"):
    os.makedirs(os.path.join(OUT, "images", split))
    os.makedirs(os.path.join(OUT, "labels", split))

robot = Supervisor()
step = int(robot.getBasicTimeStep())
camera = robot.getDevice("camera")
camera.enable(step)
camera.recognitionEnable(step)
me = robot.getSelf()

for i in range(TOTAL):
    if random.random() < 0.8:        # near a pothole or manhole
        tx, ty = random.choice(TARGETS)
        x = tx - random.uniform(2.0, 9.0)
        y = max(-2.3, min(2.3, ty + random.uniform(-2.0, 2.0)))
    else:                            # anywhere: lines, curbs, empty road
        x, y = random.uniform(-40, 33), random.uniform(-2.3, 2.3)
    me.getField("translation").setSFVec3f([x, y, 0.02])
    me.getField("rotation").setSFRotation([0, 0, 1, random.uniform(-0.35, 0.35)])
    me.resetPhysics()
    for _ in range(4):
        robot.step(step)

    lines = []
    for o in camera.getRecognitionObjects():
        if o.getModel() not in CLASSES:
            continue
        u, v = o.getPositionOnImage()[0], o.getPositionOnImage()[1]
        w, h = o.getSizeOnImage()[0], o.getSizeOnImage()[1]
        x1, y1 = max(0, u - w / 2), max(0, v - h / 2)
        x2, y2 = min(640, u + w / 2), min(480, v + h / 2)
        if x2 - x1 < 10 or y2 - y1 < 5:
            continue
        lines.append(f"{CLASSES[o.getModel()]} {(x1+x2)/1280:.6f} {(y1+y2)/960:.6f} "
                     f"{(x2-x1)/640:.6f} {(y2-y1)/480:.6f}")

    split = "val" if i % 5 == 0 else "train"
    camera.saveImage(os.path.join(OUT, "images", split, f"{i:04d}.jpg"), 90)
    with open(os.path.join(OUT, "labels", split, f"{i:04d}.txt"), "w") as f:
        f.write("\n".join(lines))
    if i % 50 == 0:
        print(i, "/", TOTAL)

with open(os.path.join(OUT, "data.yaml"), "w") as f:
    f.write("path: /content/sim_dataset\ntrain: images/train\nval: images/val\n"
            "names:\n  0: pothole\n  1: manhole\n")
shutil.make_archive(OUT, "zip", ROOT, "sim_dataset")
print("DONE -> sim_dataset.zip")
