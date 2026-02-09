"""
Dashboard Setup Verification Script
Checks that everything is installed and ready to use
"""

import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("✗ Python 3.8+ required!")
        return False
    return True


def check_package(package_name, import_name=None):
    """Check if package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"✓ {package_name} installed")
        return True
    except ImportError:
        print(f"✗ {package_name} NOT installed - Run: pip install {package_name}")
        return False


def check_camera():
    """Check if camera is accessible"""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✓ Camera available (index 0)")
            cap.release()
            return True
        else:
            print("⚠ Camera not found - Try camera index 1, 2, etc.")
            return False
    except Exception as e:
        print(f"⚠ Could not access camera: {e}")
        return False


def check_models():
    """Check available models"""
    project_root = Path(__file__).parent.parent
    models_found = []
    
    # Check pretrained models
    for model in ["yolov8n.pt", "yolov8m.pt", "yolo11n.pt"]:
        path = project_root / model
        if path.exists():
            models_found.append(f"  ✓ {model}")
    
    # Check trained models
    runs_dir = project_root / "runs" / "detect"
    if runs_dir.exists():
        for model_dir in runs_dir.iterdir():
            if model_dir.is_dir():
                best = model_dir / "weights" / "best.pt"
                last = model_dir / "weights" / "last.pt"
                if best.exists():
                    models_found.append(f"  ✓ {model_dir.name} (best.pt)")
                elif last.exists():
                    models_found.append(f"  ✓ {model_dir.name} (last.pt)")
    
    if models_found:
        print(f"✓ Found {len(models_found)} models:")
        for model in models_found[:5]:  # Show first 5
            print(model)
        if len(models_found) > 5:
            print(f"  ... and {len(models_found) - 5} more")
        return True
    else:
        print("✗ No models found in project")
        return False


def check_dashboard_files():
    """Check dashboard files exist"""
    dashboard_dir = Path(__file__).parent
    required_files = [
        "live_camera_dashboard.py",
        "web_dashboard.py",
        "templates/dashboard.html",
        "README.md",
    ]
    
    all_exist = True
    for file in required_files:
        path = dashboard_dir / file
        if path.exists():
            print(f"✓ {file}")
        else:
            print(f"✗ {file} NOT FOUND")
            all_exist = False
    
    return all_exist


def check_imports():
    """Check all required imports"""
    print("\nChecking imports...")
    required_packages = [
        ("ultralytics", "ultralytics"),
        ("opencv-python", "cv2"),
        ("pillow", "PIL"),
        ("numpy", "numpy"),
        ("flask", "flask"),  # Only for web
    ]
    
    missing = []
    for package_name, import_name in required_packages:
        if not check_package(package_name, import_name):
            missing.append(package_name)
    
    return len(missing) == 0, missing


def print_installation_command(missing_packages):
    """Print pip install command for missing packages"""
    if missing_packages:
        print("\n" + "=" * 70)
        print("INSTALLATION COMMAND (Copy & Paste):")
        print("=" * 70)
        cmd = "pip install " + " ".join(missing_packages)
        print(f"\n{cmd}\n")


def main():
    """Main verification"""
    print("=" * 70)
    print("YOLO DETECTION DASHBOARD - SETUP VERIFICATION")
    print("=" * 70)
    print()
    
    all_checks_passed = True
    
    # Check Python version
    print("Checking Python version...")
    if not check_python_version():
        all_checks_passed = False
    print()
    
    # Check packages and get missing ones
    print("Checking required packages...")
    imports_ok, missing_packages = check_imports()
    if not imports_ok:
        all_checks_passed = False
        print_installation_command(missing_packages)
    print()
    
    # Check dashboard files
    print("Checking dashboard files...")
    if not check_dashboard_files():
        all_checks_passed = False
    print()
    
    # Check camera
    print("Checking camera...")
    camera_ok = check_camera()
    if not camera_ok:
        print("  (You can still run dashboard and select camera later)")
    print()
    
    # Check models
    print("Checking available models...")
    models_ok = check_models()
    print()
    
    # Summary
    print("=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    if all_checks_passed and camera_ok and models_ok:
        print("✓ ALL CHECKS PASSED!")
        print("\nYou are ready to run the dashboard!")
        print("\nNext steps:")
        print("  1. Activate virtual environment: & venv5070/Scripts/Activate.ps1")
        print("  2. Run: python dashboard/live_camera_dashboard.py")
        print("     OR: python dashboard/web_dashboard.py")
        print("\nFor web dashboard, open: http://localhost:5000")
        return 0
    
    elif all_checks_passed:
        print("⚠ CHECKS MOSTLY PASSED")
        if not camera_ok:
            print("  - Camera not found (optional - can select later)")
        if not models_ok:
            print("  - No models found (optional - can use pretrained)")
        print("\nYou can still run the dashboard!")
        print("Just select a pretrained model if no trained models exist.")
        return 0
    
    else:
        print("✗ SOME CHECKS FAILED")
        print("\nPlease install missing packages:")
        print(f"  pip install {' '.join(missing_packages)}")
        print("\nThen run this verification script again.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
