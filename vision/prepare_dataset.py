
import hashlib
import random
import shutil
from pathlib import Path
from collections import Counter

from PIL import Image


# ==================================================
# 1. PATHS AND SETTINGS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

ORIGINAL_IMAGES = BASE_DIR / "images"
ORIGINAL_LABELS = BASE_DIR / "labels-YOLO"

OUTPUT_DIR = Path(r"E:\mayar_ai\WALLE_YOLO")

RANDOM_SEED = 42

TRAIN_RATIO = 0.70
VAL_RATIO = 0.20
TEST_RATIO = 0.10

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp"
}


# ==================================================
# 2. CHECK INPUT FOLDERS
# ==================================================

if not ORIGINAL_IMAGES.exists():
    raise FileNotFoundError(
        f"Images folder not found: {ORIGINAL_IMAGES}"
    )

if not ORIGINAL_LABELS.exists():
    raise FileNotFoundError(
        f"Labels folder not found: {ORIGINAL_LABELS}"
    )

if abs(TRAIN_RATIO + VAL_RATIO + TEST_RATIO - 1.0) > 0.0001:
    raise ValueError("Dataset split ratios must add up to 1.")


# ==================================================
# 3. PREVENT OVERWRITING EXISTING DATA
# ==================================================

if OUTPUT_DIR.exists() and any(OUTPUT_DIR.iterdir()):
    raise FileExistsError(
        f"\nOutput folder already exists and is not empty:\n"
        f"{OUTPUT_DIR}\n"
        f"\nChoose an empty output folder before running again."
    )

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 4. CREATE OUTPUT FOLDERS
# ==================================================

for split in ["train", "val", "test"]:

    (OUTPUT_DIR / "images" / split).mkdir(
        parents=True,
        exist_ok=True
    )

    (OUTPUT_DIR / "labels" / split).mkdir(
        parents=True,
        exist_ok=True
    )


# ==================================================
# 5. GET ORIGINAL DATASET FILES
# ==================================================

image_files = sorted([
    file for file in ORIGINAL_IMAGES.iterdir()
    if file.is_file()
    and file.suffix.lower() in IMAGE_EXTENSIONS
])

label_files = sorted([
    file for file in ORIGINAL_LABELS.glob("*.txt")
    if file.is_file()
])

print("=" * 50)
print("ORIGINAL DATASET")
print("=" * 50)

print("Original images:", len(image_files))
print("Original labels:", len(label_files))


# ==================================================
# 6. DATASET ANALYSIS
# ==================================================

image_formats = Counter()
image_sizes = Counter()
image_modes = Counter()

unreadable_images = 0

for image_path in image_files:

    try:

        with Image.open(image_path) as img:

            image_formats[img.format] += 1
            image_sizes[img.size] += 1
            image_modes[img.mode] += 1

            img.verify()

    except Exception:

        unreadable_images += 1


print("\n" + "=" * 50)
print("IMAGE ANALYSIS")
print("=" * 50)

print("Image formats:", image_formats)
print("Image sizes:", image_sizes)
print("Image modes:", image_modes)
print("Unreadable images:", unreadable_images)


# ==================================================
# 7. CHECK LABEL FILES
# ==================================================

image_names = {
    image.stem for image in image_files
}

label_names = {
    label.stem for label in label_files
}

images_without_labels = image_names - label_names
labels_without_images = label_names - image_names

print("\n" + "=" * 50)
print("IMAGE-LABEL MATCHING")
print("=" * 50)

print("Images without labels:", len(images_without_labels))
print("Labels without images:", len(labels_without_images))


# ==================================================
# 8. DATA CLEANING
# ==================================================

cleaned_data = []

seen_hashes = set()

removed_duplicates = 0
removed_unreadable = 0
removed_images_without_targets = 0

removed_crack_annotations = 0
removed_invalid_annotations = 0

cleaned_class_counts = Counter()


for image_path in image_files:

    label_path = ORIGINAL_LABELS / (image_path.stem + ".txt")

    # ----------------------------------------------
    # Check matching label
    # ----------------------------------------------

    if not label_path.exists():

        continue

    # ----------------------------------------------
    # Check image readability
    # ----------------------------------------------

    try:

        with Image.open(image_path) as img:
            img.verify()

    except Exception:

        removed_unreadable += 1
        continue

    # ----------------------------------------------
    # Detect exact duplicate images
    # ----------------------------------------------

    image_hash = hashlib.sha256(
        image_path.read_bytes()
    ).hexdigest()

    if image_hash in seen_hashes:

        removed_duplicates += 1
        continue

    seen_hashes.add(image_hash)

    # ----------------------------------------------
    # Read YOLO annotations
    # ----------------------------------------------

    valid_annotations = []

    with open(label_path, "r", encoding="utf-8") as file:

        lines = file.readlines()

    for line in lines:

        parts = line.strip().split()

        if len(parts) != 5:

            removed_invalid_annotations += 1
            continue

        try:

            class_value = float(parts[0])

            if not class_value.is_integer():
                removed_invalid_annotations += 1
                continue

            class_id = int(class_value)

        except ValueError:

            removed_invalid_annotations += 1
            continue

        # ------------------------------------------
        # Remove Crack (Class 1)
        # ------------------------------------------

        if class_id == 1:

            removed_crack_annotations += 1
            continue

        # ------------------------------------------
        # Keep only Pothole and Manhole
        # ------------------------------------------

        if class_id not in [0, 2]:

            removed_invalid_annotations += 1
            continue

        try:

            x_center = float(parts[1])
            y_center = float(parts[2])
            width = float(parts[3])
            height = float(parts[4])

        except ValueError:

            removed_invalid_annotations += 1
            continue

        # ------------------------------------------
        # Validate bounding box
        # ------------------------------------------

        values = [x_center, y_center, width, height]

        if not all(
            value == value
            and abs(value) != float("inf")
            for value in values
        ):

            removed_invalid_annotations += 1
            continue

        if not (
            0 <= x_center <= 1
            and 0 <= y_center <= 1
            and 0 < width <= 1
            and 0 < height <= 1
            and x_center - width / 2 >= 0
            and y_center - height / 2 >= 0
            and x_center + width / 2 <= 1
            and y_center + height / 2 <= 1
        ):

            removed_invalid_annotations += 1
            continue

        # ------------------------------------------
        # Remap Manhole: 2 -> 1
        # ------------------------------------------

        if class_id == 2:

            class_id = 1

        annotation = (
            f"{class_id} "
            f"{x_center} "
            f"{y_center} "
            f"{width} "
            f"{height}"
        )

        valid_annotations.append(annotation)

        cleaned_class_counts[class_id] += 1

    # ----------------------------------------------
    # Remove images without valid target annotations
    # ----------------------------------------------

    if not valid_annotations:

        removed_images_without_targets += 1
        continue

    cleaned_data.append({
        "image": image_path,
        "label": label_path,
        "annotations": valid_annotations
    })


# ==================================================
# 9. SHUFFLE AND SPLIT DATASET
# ==================================================

random.seed(RANDOM_SEED)

random.shuffle(cleaned_data)

total_images = len(cleaned_data)

train_count = int(total_images * TRAIN_RATIO)
val_count = int(total_images * VAL_RATIO)

train_data = cleaned_data[:train_count]

val_data = cleaned_data[
    train_count:train_count + val_count
]

test_data = cleaned_data[
    train_count + val_count:
]

splits = {
    "train": train_data,
    "val": val_data,
    "test": test_data
}


# ==================================================
# 10. SAVE CLEANED DATASET
# ==================================================

for split_name, split_data in splits.items():

    for item in split_data:

        image_path = item["image"]
        label_path = item["label"]

        destination_image = (
            OUTPUT_DIR / "images" / split_name / image_path.name
        )

        destination_label = (
            OUTPUT_DIR / "labels" / split_name /
            (image_path.stem + ".txt")
        )

        # Copy image
        shutil.copy2(
            image_path,
            destination_image
        )

        # Save cleaned annotations
        with open(
            destination_label,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(
                "\n".join(item["annotations"]) + "\n"
            )


# ==================================================
# 11. CREATE DATA.YAML
# ==================================================

yaml_content = f"""path: {OUTPUT_DIR.as_posix()}
train: images/train
val: images/val
test: images/test

nc: 2

names:
  0: pothole
  1: manhole
"""

yaml_path = OUTPUT_DIR / "data.yaml"

with open(yaml_path, "w", encoding="utf-8") as file:

    file.write(yaml_content)


# ==================================================
# 12. VERIFY FINAL DATASET
# ==================================================

verification_errors = []

for split_name in ["train", "val", "test"]:

    images_dir = OUTPUT_DIR / "images" / split_name
    labels_dir = OUTPUT_DIR / "labels" / split_name

    saved_images = [
        file for file in images_dir.iterdir()
        if file.is_file()
        and file.suffix.lower() in IMAGE_EXTENSIONS
    ]

    saved_labels = list(labels_dir.glob("*.txt"))

    saved_image_names = {
        file.stem for file in saved_images
    }

    saved_label_names = {
        file.stem for file in saved_labels
    }

    missing_labels = saved_image_names - saved_label_names
    missing_images = saved_label_names - saved_image_names

    if missing_labels:

        verification_errors.append(
            f"{split_name}: {len(missing_labels)} images without labels"
        )

    if missing_images:

        verification_errors.append(
            f"{split_name}: {len(missing_images)} labels without images"
        )


# ==================================================
# 13. FINAL REPORT
# ==================================================

print("\n" + "=" * 50)
print("DATA CLEANING REPORT")
print("=" * 50)

print("Cleaned images:", total_images)
print("Removed duplicate images:", removed_duplicates)
print("Removed images without valid targets:",
      removed_images_without_targets)
print("Removed unreadable images:", removed_unreadable)

print("Removed Crack annotations:", removed_crack_annotations)
print("Removed invalid annotations:", removed_invalid_annotations)

print("\nCleaned class distribution:")

print("Pothole (0):", cleaned_class_counts[0])
print("Manhole (1):", cleaned_class_counts[1])


print("\n" + "=" * 50)
print("DATASET SPLIT")
print("=" * 50)

for split_name, split_data in splits.items():

    print(f"{split_name}: {len(split_data)} images")


print("\n" + "=" * 50)
print("FINAL VERIFICATION")
print("=" * 50)

if verification_errors:

    print("Verification FAILED:")

    for error in verification_errors:

        print("-", error)

else:

    print("Verification PASSED")
    print("All images have matching labels.")


print("\n" + "=" * 50)
print("OUTPUT LOCATION")
print("=" * 50)

print(OUTPUT_DIR)
print("data.yaml created:", yaml_path.exists())

print("\nDATASET PREPARATION FINISHED.")
