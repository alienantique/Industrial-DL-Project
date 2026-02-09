#!/usr/bin/env python
"""
Smart Dashboard Launcher
Automatically selects and runs the best dashboard for your system
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Main launcher"""
    print("=" * 70)
    print("YOLO LIVE DETECTION DASHBOARD LAUNCHER")
    print("=" * 70)
    print()
    
    # Get project root
    project_root = Path(__file__).parent.parent
    
    print("Available Dashboard Options:")
    print()
    print("[1] Modern Dashboard (PyQt5) ⭐ RECOMMENDED")
    print("    - Professional dark theme")
    print("    - High-performance UI")
    print("    - Best visual experience")
    print()
    print("[2] Desktop Dashboard (Tkinter)")
    print("    - Fast standalone application")
    print("    - No network needed")
    print("    - Minimal dependencies")
    print()
    print("[3] Web Dashboard (Flask)")
    print("    - Modern web interface")
    print("    - Access from any browser")
    print("    - Best for team/mobile access")
    print()
    
    choice = input("Select option (1, 2, or 3, default=1): ").strip() or "1"
    
    if choice == "1":
        print("\n" + "=" * 70)
        print("Starting Modern Dashboard...")
        print("=" * 70 + "\n")
        
        script = project_root / "dashboard" / "modern_dashboard.py"
        try:
            subprocess.run(
                [sys.executable, str(script)],
                cwd=str(project_root),
                check=True
            )
        except subprocess.CalledProcessError as e:
            print(f"\n❌ Error: {e}")
            print("\nTroubleshooting:")
            print("1. Check virtual environment is activated")
            print("2. Run: pip install PyQt5 opencv-python ultralytics")
            sys.exit(1)
        except FileNotFoundError:
            print(f"\n❌ Script not found: {script}")
            sys.exit(1)
    
    elif choice == "2":
        print("\n" + "=" * 70)
        print("Starting Desktop Dashboard...")
        print("=" * 70 + "\n")
        
        script = project_root / "dashboard" / "live_camera_dashboard.py"
        try:
            subprocess.run(
                [sys.executable, str(script)],
                cwd=str(project_root),
                check=True
            )
        except subprocess.CalledProcessError as e:
            print(f"\n❌ Error: {e}")
            print("\nTroubleshooting:")
            print("1. Check virtual environment is activated")
            print("2. Run: pip install opencv-python pillow ultralytics")
            sys.exit(1)
        except FileNotFoundError:
            print(f"\n❌ Script not found: {script}")
            sys.exit(1)
    
    elif choice == "3":
        print("\n" + "=" * 70)
        print("Starting Web Dashboard...")
        print("=" * 70 + "\n")
        
        script = project_root / "dashboard" / "web_dashboard.py"
        try:
            subprocess.run(
                [sys.executable, str(script)],
                cwd=str(project_root),
                check=True
            )
        except subprocess.CalledProcessError as e:
            print(f"\n❌ Error: {e}")
            print("\nTroubleshooting:")
            print("1. Check virtual environment is activated")
            print("2. Run: pip install flask opencv-python pillow ultralytics")
            print("3. Make sure port 5000 is not in use")
            sys.exit(1)
        except FileNotFoundError:
            print(f"\n❌ Script not found: {script}")
            sys.exit(1)
    
    else:
        print("❌ Invalid choice. Please select 1, 2, or 3.")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ Dashboard closed by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)
