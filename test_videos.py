from ultralytics import YOLO

print("Loading model...")
model = YOLO("runs/detect/ppe_l80fg_fressh/weights/last.pt")

print("Starting video inference...")
results = model.predict(
    source="videos",
    imgsz=640,
    conf=0.35,
    iou=0.5,
    save=True,
    show_conf=True,
    vid_stride=2,
    stream=False   # ⬅ IMPORTANT: turn OFF stream to see logs
)

print("Inference complete.")
