# Installation & Setup Guide

Complete guide for setting up and running the YOLO Detection Dashboard.

## Prerequisites

- Python 3.8+ installed
- Virtual environment already created (`venv5070`)
- Windows 10/11 (or Linux/macOS with Python)

## Step-by-Step Setup

### 1. Activate Virtual Environment

**PowerShell:**
```powershell
& D:\industrial_dl_project\venv5070\Scripts\Activate.ps1
```

**Command Prompt (CMD):**
```cmd
D:\industrial_dl_project\venv5070\Scripts\activate.bat
```

**Linux/macOS:**
```bash
source path/to/venv5070/bin/activate
```

### 2. Install Dependencies

Choose based on which dashboard you want to use:

**For Desktop Dashboard:**
```powershell
pip install opencv-python pillow ultralytics
```

**For Web Dashboard:**
```powershell
pip install flask opencv-python pillow ultralytics
```

**For Both:**
```powershell
pip install flask opencv-python pillow ultralytics
```

### 3. Launch Dashboard

You have multiple options:

**Option A: Double-click run_dashboard.bat (Windows)**
- Browse to `dashboard/` folder
- Double-click `run_dashboard.bat`
- Select option 1 or 2

**Option B: Run PowerShell launcher**
```powershell
& venv5070/Scripts/Activate.ps1
python dashboard/run_dashboard.ps1
```

**Option C: Run Python launcher**
```powershell
& venv5070/Scripts/Activate.ps1
python dashboard/run_dashboard.py
```

**Option D: Run desktop directly**
```powershell
& venv5070/Scripts/Activate.ps1
python dashboard/live_camera_dashboard.py
```

**Option E: Run web directly**
```powershell
& venv5070/Scripts/Activate.ps1
python dashboard/web_dashboard.py
```

Then open browser to: http://localhost:5000

## First Time Usage

1. Launch the dashboard using one of the methods above
2. Wait for models to load (can take 30+ seconds)
3. Select a model from dropdown (start with YOLOv8 Nano)
4. Make sure camera index is correct (usually 0)
5. Click "Start Detection"
6. Adjust confidence/IOU sliders as needed

## Verification

To verify everything is working:

```powershell
# Activate environment
& venv5070/Scripts/Activate.ps1

# Test imports
python -c "import cv2; import ultralytics; import flask; print('All imports OK!')"

# Test camera
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK!' if cap.isOpened() else 'Camera ERROR')"
```

## File Descriptions

| File | Purpose |
|------|---------|
| `live_camera_dashboard.py` | Desktop app using Tkinter |
| `web_dashboard.py` | Flask web server |
| `templates/dashboard.html` | Web UI for Flask |
| `run_dashboard.bat` | Windows batch launcher |
| `run_dashboard.ps1` | Windows PowerShell launcher |
| `run_dashboard.py` | Python launcher (cross-platform) |
| `README.md` | Complete documentation |
| `QUICK_START.py` | Setup reference guide |

## Updating Models

Models are auto-discovered from `runs/detect/` folder.

To use a newly trained model:
1. Make sure weights are in `runs/detect/[model_name]/weights/best.pt`
2. Restart the dashboard
3. New model will appear in dropdown automatically

## Troubleshooting

### "ModuleNotFoundError: No module named 'ultralytics'"
**Solution:** Run `pip install ultralytics` in activated environment

### "Cannot open camera"
**Solutions:**
1. Try different camera index (1, 2, 3)
2. Check camera is not used by another app
3. Reboot computer
4. Check device manager for camera

### "Port 5000 already in use"
**Solutions:**
1. Close other Flask apps
2. Change port in web_dashboard.py:
   ```python
   app.run(port=5001)
   ```
3. Kill process using port:
   ```powershell
   Get-Process -Id (Get-NetTCPConnection -LocalPort 5000).OwningProcess | Stop-Process
   ```

### "Model not found or won't load"
**Solutions:**
1. Check weights file exists:
   ```
   runs/detect/[model_name]/weights/best.pt
   ```
2. Ensure path is correct
3. Try pretrained model first (YOLOv8)

### "Low FPS / Slow detection"
**Solutions:**
1. Use YOLOv8n (nano) instead of larger models
2. Lower confidence threshold slightly
3. Close other applications
4. Check CPU/GPU usage in Task Manager
5. Update GPU drivers if available

## Next Steps

After successful setup:

1. ✅ Test with different models
2. ✅ Train custom models
3. ✅ Save detection results
4. ✅ Deploy on edge devices
5. ✅ Integrate with external systems

## Getting Help

Check these resources:

1. **Dashboard README**: `dashboard/README.md`
2. **Quick Start Guide**: `dashboard/QUICK_START.py`
3. **YOLO Docs**: https://docs.ultralytics.com/
4. **OpenCV Docs**: https://docs.opencv.org/
5. **Flask Docs**: https://flask.palletsprojects.com/

## System Requirements

### Minimum
- CPU: Intel i5 or equivalent
- RAM: 4GB
- Storage: 2GB free
- Camera: Any USB webcam
- Display: 1280x800

### Recommended
- CPU: Intel i7 or Ryzen 5
- RAM: 8GB+
- GPU: NVIDIA (RTX 3050 or better)
- Camera: 1080p
- Display: 1920x1080+

## Performance Benchmarks

Typical performance on i7-8700K with RTX 2070:

| Model | Inference | FPS | Accuracy |
|-------|-----------|-----|----------|
| YOLOv8n | 5-8ms | 120+ | Good |
| YOLOv8m | 15-20ms | 50-60 | Better |
| YOLOv8l | 40-50ms | 20-25 | Best |
| Custom (trained) | Variable | Variable | Specific domain |

## Support Checklist

Before asking for help, verify:
- [ ] Virtual environment activated
- [ ] All packages installed (`pip list`)
- [ ] Camera working (`cv2` test)
- [ ] Model files exist
- [ ] Sufficient disk space (>500MB)
- [ ] Sufficient RAM (>2GB free)
- [ ] Python 3.8+ version

## Quick Reference

```powershell
# Activate environment
& venv5070/Scripts/Activate.ps1

# Install all dependencies
pip install flask opencv-python pillow ultralytics

# Run desktop dashboard
python dashboard/live_camera_dashboard.py

# Run web dashboard
python dashboard/web_dashboard.py

# List installed packages
pip list | grep -E "opencv|ultralytics|flask|pillow"

# Check Python version
python --version

# Check YOLO version
python -c "import ultralytics; print(ultralytics.__version__)"
```

Happy detecting! 🚀
