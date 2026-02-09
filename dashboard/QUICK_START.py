"""
Quick Start Guide for YOLO Detection Dashboards
Two options: Desktop (Tkinter) or Web (Flask) based
"""

# ============================================================================
# OPTION 1: DESKTOP DASHBOARD (Tkinter)
# ============================================================================

# Installation:
# Make sure you have all dependencies
# Run in PowerShell (from project root):

# & venv5070/Scripts/Activate.ps1
# pip install opencv-python pillow ultralytics

# Then start the dashboard:
# python dashboard/live_camera_dashboard.py

# FEATURES:
# ✓ No internet required
# ✓ Direct camera access
# ✓ Real-time detection
# ✓ Model switching
# ✓ Adjustable thresholds
# ✓ FPS and detection counter

# ADVANTAGES:
# - Standalone application
# - No web server needed
# - Full control over display
# - Lower latency
# - Works offline

# ============================================================================
# OPTION 2: WEB DASHBOARD (Flask)
# ============================================================================

# Installation:
# Run in PowerShell (from project root):

# & venv5070/Scripts/Activate.ps1
# pip install flask opencv-python pillow ultralytics

# Then start the web server:
# python dashboard/web_dashboard.py

# Access in browser:
# http://localhost:5000

# FEATURES:
# ✓ Modern web interface
# ✓ Responsive design
# ✓ Access from any browser
# ✓ Network access (can expose to local network)
# ✓ Real-time frame streaming

# ADVANTAGES:
# - Beautiful modern UI
# - Works on mobile
# - Can be accessed remotely (with port forwarding)
# - Better for team collaboration
# - Easy to deploy

# ============================================================================
# COMPARISON
# ============================================================================

# Feature                  | Desktop (Tkinter) | Web (Flask)
# -------------------------|-------------------|------------------
# Installation             | Simple            | Simple
# Setup time              | ~1 minute         | ~2 minutes
# Performance             | Excellent         | Good
# Accessibility           | Local only        | Network capable
# Mobile support          | No                | Yes
# UI customization        | Limited           | Excellent
# Deployment              | Direct run        | Flask server
# Offline capability      | Yes               | Yes (local)

# ============================================================================
# RECOMMENDED USAGE
# ============================================================================

# Use DESKTOP (Tkinter) if:
# - You're working on a single machine
# - You want the fastest performance
# - You don't need web interface
# - You want minimal dependencies

# Use WEB (Flask) if:
# - You want a modern interface
# - Multiple people need to monitor
# - You want mobile/tablet access
# - You plan to deploy on a server

# ============================================================================
# TROUBLESHOOTING
# ============================================================================

# Problem: ModuleNotFoundError
# Solution: Make sure virtual environment is activated:
#   & venv5070/Scripts/Activate.ps1

# Problem: Camera not working
# Solution: 
#   - Try camera index 0, 1, 2, etc.
#   - Make sure no other app is using camera
#   - Check camera permissions

# Problem: Model loading fails
# Solution:
#   - Check model path exists
#   - Ensure weights/ folder contains best.pt or last.pt
#   - Try a pretrained model first

# Problem: Web page won't load
# Solution:
#   - Make sure Flask server is running
#   - Check http://localhost:5000
#   - Try http://127.0.0.1:5000
#   - Check firewall settings

# Problem: Low FPS
# Solution:
#   - Use smaller model (YOLOv8n)
#   - Lower confidence threshold
#   - Close other applications
#   - Upgrade GPU

# ============================================================================
# KEYBOARD SHORTCUTS
# ============================================================================

# Desktop Dashboard:
#   - Close window: Stop detection and exit

# Web Dashboard:
#   - Ctrl+R: Refresh page
#   - F12: Open developer console
#   - Ctrl+Shift+M: Toggle mobile view

# ============================================================================
# CONFIGURATION
# ============================================================================

# Default Detection Parameters:
# - Confidence Threshold: 0.35 (0-1, higher = stricter)
# - IOU Threshold: 0.6 (0-1, higher = less NMS)

# Optimal settings by use case:
# - Crowded scenes: Confidence 0.25-0.30, IOU 0.7
# - Normal scenes: Confidence 0.35-0.40, IOU 0.6
# - High precision: Confidence 0.50-0.60, IOU 0.5

# ============================================================================
# NEXT STEPS
# ============================================================================

# 1. Train new models
# 2. Add custom classes
# 3. Save detection logs
# 4. Deploy on edge devices
# 5. Connect to IP cameras
# 6. Integrate with external systems

# ============================================================================
# SUPPORT
# ============================================================================

# For issues, check:
# 1. Console output for error messages
# 2. Model path and availability
# 3. Camera connection and permissions
# 4. Virtual environment activation
# 5. Required packages installation

# Project Structure:
# dashboard/
# ├── live_camera_dashboard.py   (Desktop)
# ├── web_dashboard.py           (Web server)
# ├── templates/
# │   └── dashboard.html         (Web UI)
# ├── README.md                  (Full documentation)
# └── QUICK_START.py            (This file)

print("✓ Dashboard setup complete!")
print("\nChoose one of the options above and start your detection dashboard!")
