from ultralytics import YOLO

def main():
    # ✅ TRUE fresh start (COCO pretrained, no PPE history)
    model = YOLO("yolo11n.pt")

    model.train(
        data="datasets/PPE_Detection/data.yaml",
        epochs=50,
        imgsz=640,
        batch=8,
        lr0=0.001,
        workers=2,
        amp=True,
        mosaic=0.5,
        close_mosaic=10,
        val=False,
        resume=False,              # 🔥 FORCE fresh training
        name="ppe_l80fg_fressh"     # 🔥 NEW run name
    )

if __name__ == "__main__":
    main()
