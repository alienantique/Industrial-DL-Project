from ultralytics import YOLO
from pathlib import Path
import cv2
import numpy as np

def draw_zones(frame, zones):
    for name, zone in zones.items():
        pts = np.array(zone["points"], np.int32)
        pts = pts.reshape((-1, 1, 2))
        cv2.polylines(frame, [pts], isClosed=True, color=(0, 0, 255), thickness=2)
        cv2.putText(
            frame,
            f"RESTRICTED ZONE",
            (pts[0][0][0], pts[0][0][1] - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 255),
            2
        )


def main():
    model = YOLO("runs/detect/30_epoches/weights/best.pt")

    video_dir = Path("videos")
    assert video_dir.exists(), "videos folder not found"

    videos = list(video_dir.glob("*.mp4"))
    print(f"Found {len(videos)} videos")

    for video in videos:
        print(f"Processing: {video.name}")

        model.predict(
            source=str(video),
            conf=0.35,
            iou=0.6,
            save=True,
            save_txt=False,
            save_conf=True,
            show=False
        )

def draw_zone_violations(frame, violations):
    for v in violations:
        x1, y1, x2, y2 = v["box"]
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
        cv2.putText(
            frame,
            "ZONE VIOLATION",
            (x1, y1 - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 255),
            2
        )


if __name__ == "__main__":
    main()
