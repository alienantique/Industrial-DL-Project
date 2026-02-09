from ultralytics import YOLO

def main():
    model = YOLO("runs/detect/ppe_l80fg_clean/weights/last.pt")

    model.train(
        data="datasets/ppe_dataset/data.yaml",
        epochs=50,
        resume=True,
        workers=2,          # NEVER 4
        mosaic=0.1,         # VERY LOW
        imgsz=640,          # REDUCE
        cache=False,
        amp=False,
        patience=0
)


if __name__ == "__main__":
    main()
 