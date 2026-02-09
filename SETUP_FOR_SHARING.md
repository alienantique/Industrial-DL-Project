# Setup Guide for Shared Project

## Quick Start for Collaborators

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd industrial_dl_project
```

### 2. Create Virtual Environment
```bash
python -m venv venv5070
# On Windows PowerShell:
.\venv5070\Scripts\Activate.ps1
# On Linux/Mac:
source venv5070/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Download Datasets (Choose One)

#### Option A: Download from Roboflow (Recommended)
Each dataset folder has Roboflow links in the README files:
- `datasets/helmetvestperson_dataset/README.roboflow.txt`
- `datasets/PPE_DATA/README.roboflow.txt`
- `datasets/ppe_dataset/README.roboflow.txt`
- `datasets/PPE_Detection/README.roboflow.txt`

Or use Roboflow CLI:
```bash
pip install roboflow
roboflow datasets download -n <dataset-name> -l <location>
```

#### Option B: Contact Project Owner
Ask for the dataset link or access to shared storage.

### 5. Download Pre-trained Models
```bash
cd d:\industrial_dl_project
wget https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8n.pt
wget https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8m.pt
wget https://github.com/ultralytics/assets/releases/download/v0.0.1/yolo11n.pt
```

Or use Python:
```python
from ultralytics import YOLO
YOLO('yolov8n.pt')  # Auto-downloads if not present
```

### 6. Access Trained Models
Trained models are stored in `runs/detect/` and auto-discovered by the dashboard.
- If you don't have them, trained models won't appear in the dashboard dropdown
- You can train your own using the training scripts

### 7. Launch Dashboard
```bash
python dashboard/web_dashboard.py
```
Then open: **http://localhost:5000**

## What's NOT Included (By Design)

- ❌ **Datasets** (too large, available via Roboflow links)
- ❌ **Model weights** `*.pt` files (auto-downloaded when needed)
- ❌ **Training outputs** in `runs/` (can be regenerated)
- ❌ **Videos** in `videos/` (your camera feeds)
- ❌ **Virtual environment** (install fresh in step 2)

## File Structure
```
industrial_dl_project/
├── dashboard/          # Web/Desktop dashboards
├── training/           # Training scripts
├── inference/          # Inference utilities
├── posture/            # Posture detection module
├── tools/              # Utility scripts
├── YOLOv8/             # Model configs
└── datasets/           # Roboflow dataset links (empty, download manually)
```

## Troubleshooting

**Q: Dashboard won't start?**
- Ensure all dependencies installed: `pip install -r requirements.txt`
- Check if port 5000 is available
- Try: `python dashboard/web_dashboard.py --host 0.0.0.0 --port 8080`

**Q: Models not showing in dropdown?**
- Download pre-trained models or train new ones
- Models load from `runs/detect/*/weights/best.pt`

**Q: ImportError for datasets?**
- Download datasets from Roboflow links in `datasets/*/README.roboflow.txt`
- Update the data paths in training scripts if needed

## Contributing

1. Create a branch: `git checkout -b feature/your-feature`
2. Make changes
3. Commit: `git commit -am "Your message"`
4. Push: `git push origin feature/your-feature`
5. Create Pull Request

---
**Note:** Always keep datasets and model weights out of git using `.gitignore`
