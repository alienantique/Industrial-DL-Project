from pathlib import Path

DATASET_ROOT = "datasets/PPE_Detection"  # CHANGE if needed

SPLITS = ["train", "val", "test"]

IMAGE_EXTS = [".jpg", ".jpeg", ".png", ".bmp", ".webp"]

def cleanup_split(split):
    img_dir = Path(f"{DATASET_ROOT}/images/{split}")
    lbl_dir = Path(f"{DATASET_ROOT}/labels/{split}")

    if not img_dir.exists() or not lbl_dir.exists():
        print(f"[SKIP] {split} (missing folders)")
        return

    images = {}
    for ext in IMAGE_EXTS:
        for img in img_dir.glob(f"*{ext}"):
            images[img.stem] = img

    labels = {lbl.stem: lbl for lbl in lbl_dir.glob("*.txt")}

    removed_images = 0
    removed_labels = 0

    # Remove images without labels
    for stem, img in images.items():
        if stem not in labels:
            img.unlink()
            removed_images += 1

    # Remove labels without images OR empty labels
    for stem, lbl in labels.items():
        if stem not in images or lbl.stat().st_size == 0:
            lbl.unlink()
            removed_labels += 1

    print(f"[{split}] Removed {removed_images} images and {removed_labels} labels")

def main():
    for split in SPLITS:
        cleanup_split(split)
    print("Cleanup complete.")

if __name__ == "__main__":
    main()
