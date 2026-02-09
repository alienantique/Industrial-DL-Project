#!/usr/bin/env python
"""
Auto-setup and launch dashboard
Installs missing packages and runs Modern Dashboard
"""

import subprocess
import sys
from pathlib import Path

def check_and_install_packages():
    """Check and install required packages"""
    packages = {
        'PyQt5': 'PyQt5',
        'cv2': 'opencv-python',
        'ultralytics': 'ultralytics',
        'numpy': 'numpy'
    }
    
    print("Checking required packages...")
    missing = []
    
    for import_name, package_name in packages.items():
        try:
            __import__(import_name)
            print(f"✓ {package_name} installed")
        except ImportError:
            print(f"✗ {package_name} missing")
            missing.append(package_name)
    
    if missing:
        print(f"\nInstalling {len(missing)} missing package(s)...")
        print(f"Command: pip install {' '.join(missing)}\n")
        
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing)
            print("\n✓ Installation complete!")
        except subprocess.CalledProcessError:
            print("\n✗ Installation failed. Please run manually:")
            print(f"pip install {' '.join(missing)}")
            return False
    
    return True

def main():
    """Main function"""
    print("=" * 70)
    print("YOLO MODERN DASHBOARD - AUTO SETUP & LAUNCH")
    print("=" * 70)
    print()
    
    # Check and install packages
    if not check_and_install_packages():
        sys.exit(1)
    
    # Run modern dashboard
    print("\n" + "=" * 70)
    print("Launching Modern Dashboard...")
    print("=" * 70 + "\n")
    
    project_root = Path(__file__).parent.parent
    dashboard_script = project_root / "dashboard" / "modern_dashboard.py"
    
    try:
        subprocess.run(
            [sys.executable, str(dashboard_script)],
            cwd=str(project_root),
            check=False  # Don't exit if dashboard closes normally
        )
    except Exception as e:
        print(f"\n✗ Error launching dashboard: {e}")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ Dashboard closed")
        sys.exit(0)
