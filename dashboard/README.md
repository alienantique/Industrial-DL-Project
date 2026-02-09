# 🎥 YOLO Live Detection Dashboard

Professional real-time object detection dashboard with live camera feed, model selection, and adjustable detection parameters. Choose between a desktop application or web-based interface.

## 🌟 Features

- ✅ **Live Camera Feed**: Real-time video streaming from webcam or IP camera
- ✅ **Model Switching**: Switch between trained and pretrained YOLO models instantly
- ✅ **Smart Model Discovery**: Automatically finds all trained models in project
- ✅ **Adjustable Thresholds**: Fine-tune confidence and IOU on-the-fly
- ✅ **Live Statistics**: Real-time FPS counter and detection count
- ✅ **Bounding Boxes**: Instant visualization of detections
- ✅ **Cross-Platform**: Works on Windows, Linux, macOS
- ✅ **Two Interfaces**: Choose desktop or web version

## 🚀 Quick Start (30 seconds)

### Option 1: Desktop Dashboard (Recommended for single machine)

```powershell
# Activate virtual environment
& venv5070/Scripts/Activate.ps1

# Install dependencies (one time)
pip install opencv-python pillow ultralytics

# Run dashboard
python dashboard/live_camera_dashboard.py
```

### Option 2: Web Dashboard (Recommended for team/mobile access)

```powershell
# Activate virtual environment
& venv5070/Scripts/Activate.ps1

# Install dependencies (one time)
pip install flask opencv-python pillow ultralytics

# Run web server
python dashboard/web_dashboard.py
```

Then open browser to: **http://localhost:5000**

### Option 3: Smart Launcher (Let system choose)

```powershell
# Activate virtual environment
& venv5070/Scripts/Activate.ps1

# Run launcher
python dashboard/run_dashboard.py
```

Select which interface you want (desktop or web)

## 📊 Comparison

| Feature | Desktop | Web |
|---------|---------|-----|
| **Setup Time** | < 1 min | < 2 min |
| **Performance** | ⚡ Excellent | ⚡⚡ Good |
| **UI** | Simple/functional | Modern/beautiful |
| **Mobile Support** | ❌ No | ✅ Yes |
| **Network Access** | Local only | Local + Network |
| **Installation** | Minimal | Minimal |
| **Best For** | Single user | Teams |

## 🎯 Available Models

The dashboard automatically discovers:

### Pretrained Models
- **YOLOv8 Nano** - Fastest, lowest accuracy
- **YOLOv8 Medium** - Balanced speed/accuracy
- **YOLOv11 Nano** - Latest nano model

### Trained Models
All models in `runs/detect/` with best.pt or last.pt:
- `cs_yolo11_final` - Custom trained
- `ppe_l80fg_clean` - PPE detection
- `cs_yolo11_ppe_extended` - PPE + Custom
- And more...

## 🎮 Dashboard Controls

### Model Selection
- **Select Model**: Dropdown with auto-discovered models
- **Camera Index**: Choose USB camera (0=default, 1=second, etc.)
- **Start/Stop**: Begin and end detection

### Detection Settings
- **Confidence Threshold** (0.0-1.0): Minimum detection confidence
  - 0.25: Detect more, more false positives
  - 0.35: Recommended default
  - 0.60: Detect only high-confidence objects
- **IOU Threshold** (0.0-1.0): Intersection Over Union for NMS
  - 0.50: Remove more overlaps
  - 0.60: Recommended default
  - 0.75: Keep more overlapping boxes

### Statistics (Real-time)
- **FPS**: Frames per second
- **Detections**: Number of objects detected
- **Status**: Current operation status

## 📈 Performance Tips

### Get Better FPS
1. Use smaller model (YOLOv8n)
2. Lower confidence threshold slightly
3. Close other applications
4. Reduce frame resolution
5. Use GPU if available

### Get Better Detections
1. Lower confidence threshold (0.25-0.30)
2. Train model on your specific data
3. Adjust IOU threshold (0.5-0.7)
4. Improve lighting conditions
5. Use higher-quality camera

### Optimal Settings by Use Case

**Crowded Scenes**
```
Confidence: 0.25
IOU: 0.7
Model: YOLOv8m or larger
```

**Normal Office/Factory**
```
Confidence: 0.35-0.40
IOU: 0.6
Model: YOLOv8n or m
```

**High Precision Required**
```
Confidence: 0.50-0.60
IOU: 0.5
Model: Large model (trained)
```

## 🔧 Troubleshooting

### Camera Issues
```
Problem: "Cannot open camera 0"
Solution:
  1. Try camera index 1, 2, 3, etc.
  2. Close other apps using camera
  3. Check camera is not disconnected
  4. Restart application
```

### Model Loading Issues
```
Problem: "ModuleNotFoundError"
Solution:
  1. Activate virtual environment first
  2. pip install ultralytics opencv-python
  3. Check model path exists
```

### Web Dashboard Won't Load
```
Problem: Cannot access localhost:5000
Solution:
  1. Check Flask server is running (no errors)
  2. Try http://127.0.0.1:5000 instead
  3. Check port 5000 isn't used (netstat -ano | findstr 5000)
  4. Disable firewall temporarily
```

### Low FPS Performance
```
Problem: FPS is too low
Solution:
  1. Close background applications
  2. Use smaller model (YOLOv8n)
  3. Check CPU/GPU usage (Task Manager)
  4. Lower input resolution
  5. Reduce detection frequency
```

## 📁 Project Structure

```
industrial_dl_project/
├── dashboard/
│   ├── live_camera_dashboard.py      # Desktop app (Tkinter)
│   ├── web_dashboard.py              # Web server (Flask)
│   ├── run_dashboard.py              # Smart launcher
│   ├── templates/
│   │   └── dashboard.html            # Web UI
│   ├── README.md                     # This file
│   ├── QUICK_START.py                # Setup guide
│   └── __pycache__/                  # Cache (auto)
├── runs/detect/
│   ├── cs_yolo11_final/weights/best.pt
│   ├── ppe_l80fg_clean/weights/best.pt
│   └── ... (other trained models)
├── yolov8n.pt                        # Pretrained weights
├── yolov8m.pt
└── yolo11n.pt
```

## 🔌 Hardware Recommendations

### Minimum Requirements
- CPU: Intel i5 or equivalent
- RAM: 4GB
- Camera: Any USB webcam
- Display: 1280x800

### Recommended
- CPU: Intel i7 or Ryzen 5
- RAM: 8GB+
- GPU: NVIDIA (for faster inference)
- Camera: 1080p or higher
- Display: 1920x1080 or larger

## 🚀 Advanced Usage

### Connect to IP Camera
Modify the camera source in script:
```python
camera = CameraThread("rtsp://camera_ip:554/stream")
```

### Save Detection Results
Add logging to detect API response and save to file

### Multi-Camera Support
Run multiple dashboard instances on different ports

### Export Video with Detections
Extend the recording functionality in detection loop

## 📝 Keyboard Commands

**Desktop Dashboard**
- `Close window` - Exit application

**Web Dashboard**
- `Ctrl+R` - Refresh page
- `F12` - Open developer tools
- `Ctrl+Shift+M` - Toggle mobile view

## 🎓 Learning Resources

- [YOLO Documentation](https://docs.ultralytics.com/)
- [OpenCV Docs](https://docs.opencv.org/)
- [Flask Documentation](https://flask.palletsprojects.com/)

## 📞 Support

**Common Issues:**
1. Check virtual environment is activated
2. Verify all dependencies are installed
3. Test camera separately with `cv2` test
4. Check model files exist in correct location

**Debug Mode:**
Add this to Python scripts for verbose output:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📜 License

Part of Industrial Detection Project

## 🎉 Next Steps

1. ✅ Run the dashboard
2. ✅ Test with different models
3. ✅ Adjust thresholds for your use case
4. ✅ Train custom models
5. ✅ Deploy on edge devices
6. ✅ Integrate with external systems

**Happy detecting! 🚀**
