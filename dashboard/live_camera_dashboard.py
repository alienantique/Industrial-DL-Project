"""
Live Camera Dashboard for YOLO Object Detection
Real-time detection with switchable model selection
"""

import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
import threading
import queue
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import time
from datetime import datetime

class CameraFeed:
    """Handles camera feed capture in separate thread"""
    def __init__(self, camera_source=0):
        self.camera_source = camera_source
        self.cap = cv2.VideoCapture(camera_source)
        self.frame_queue = queue.Queue(maxsize=1)
        self.running = False
        self.thread = None
        
    def start(self):
        """Start camera feed thread"""
        if not self.cap.isOpened():
            raise RuntimeError(f"Cannot open camera {self.camera_source}")
        self.running = True
        self.thread = threading.Thread(target=self._capture_frames, daemon=True)
        self.thread.start()
        
    def _capture_frames(self):
        """Continuously capture frames from camera"""
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                # Try to put frame in queue, dropping oldest if full
                try:
                    self.frame_queue.put_nowait(frame)
                except queue.Full:
                    try:
                        self.frame_queue.get_nowait()
                        self.frame_queue.put_nowait(frame)
                    except:
                        pass
            else:
                time.sleep(0.01)
    
    def get_frame(self):
        """Get latest frame from queue"""
        try:
            return self.frame_queue.get_nowait()
        except queue.Empty:
            return None
    
    def stop(self):
        """Stop camera feed"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)
        self.cap.release()


class LiveDashboard:
    """Main dashboard application"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("YOLO Live Detection Dashboard")
        self.root.geometry("1400x800")
        
        # Project paths
        self.project_root = Path(__file__).parent.parent
        self.models_root = self.project_root / "runs" / "detect"
        
        # State variables
        self.camera = None
        self.current_model = None
        self.current_model_path = None
        self.running = False
        self.fps = 0
        self.frame_count = 0
        self.last_time = time.time()
        self.detections = []
        self.confidence_threshold = 0.35
        self.iou_threshold = 0.6
        
        # Setup UI
        self._setup_ui()
        self._load_available_models()
        
    def _setup_ui(self):
        """Setup user interface"""
        # Top control panel
        control_frame = ttk.LabelFrame(self.root, text="Detection Controls", padding=10)
        control_frame.pack(fill=ttk.X, padx=10, pady=10)
        
        # Model selection
        ttk.Label(control_frame, text="Select Model:").pack(side=ttk.LEFT, padx=5)
        self.model_var = tk.StringVar()
        self.model_combo = ttk.Combobox(
            control_frame,
            textvariable=self.model_var,
            state="readonly",
            width=40
        )
        self.model_combo.pack(side=ttk.LEFT, padx=5)
        self.model_combo.bind("<<ComboboxSelected>>", self._on_model_changed)
        
        # Camera selection
        ttk.Label(control_frame, text="Camera:").pack(side=ttk.LEFT, padx=5)
        self.camera_var = tk.StringVar(value="0")
        self.camera_spin = ttk.Spinbox(
            control_frame,
            from_=0,
            to=10,
            textvariable=self.camera_var,
            width=5,
            state="readonly"
        )
        self.camera_spin.pack(side=ttk.LEFT, padx=5)
        
        # Start/Stop button
        self.start_button = ttk.Button(
            control_frame,
            text="Start Detection",
            command=self._toggle_detection
        )
        self.start_button.pack(side=ttk.LEFT, padx=5)
        
        # Settings frame
        settings_frame = ttk.LabelFrame(control_frame, text="Settings", padding=5)
        settings_frame.pack(side=ttk.LEFT, padx=20, fill=ttk.X, expand=True)
        
        # Confidence threshold
        ttk.Label(settings_frame, text="Confidence:").pack(side=ttk.LEFT, padx=5)
        self.conf_var = tk.DoubleVar(value=0.35)
        self.conf_scale = ttk.Scale(
            settings_frame,
            from_=0.0,
            to=1.0,
            orient=ttk.HORIZONTAL,
            variable=self.conf_var,
            command=self._update_threshold
        )
        self.conf_scale.pack(side=ttk.LEFT, padx=5, fill=ttk.X, expand=True)
        self.conf_label = ttk.Label(settings_frame, text="0.35")
        self.conf_label.pack(side=ttk.LEFT, padx=5)
        
        # IOU threshold
        ttk.Label(settings_frame, text="IOU:").pack(side=ttk.LEFT, padx=5)
        self.iou_var = tk.DoubleVar(value=0.6)
        self.iou_scale = ttk.Scale(
            settings_frame,
            from_=0.0,
            to=1.0,
            orient=ttk.HORIZONTAL,
            variable=self.iou_var,
            command=self._update_threshold
        )
        self.iou_scale.pack(side=ttk.LEFT, padx=5, fill=ttk.X, expand=True)
        self.iou_label = ttk.Label(settings_frame, text="0.60")
        self.iou_label.pack(side=ttk.LEFT, padx=5)
        
        # Video display frame
        display_frame = ttk.LabelFrame(self.root, text="Live Camera Feed", padding=5)
        display_frame.pack(fill=ttk.BOTH, expand=True, padx=10, pady=10)
        
        # Canvas for video
        self.canvas = tk.Canvas(display_frame, bg="black", highlightthickness=0)
        self.canvas.pack(fill=ttk.BOTH, expand=True)
        
        # Status frame at bottom
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill=ttk.X, padx=10, pady=10)
        
        self.status_label = ttk.Label(
            status_frame,
            text="Ready. Select a model and click 'Start Detection'",
            relief=ttk.SUNKEN
        )
        self.status_label.pack(fill=ttk.X, side=ttk.LEFT, expand=True, padx=5)
        
        self.fps_label = ttk.Label(status_frame, text="FPS: 0")
        self.fps_label.pack(side=ttk.LEFT, padx=5)
        
        self.detections_label = ttk.Label(status_frame, text="Detections: 0")
        self.detections_label.pack(side=ttk.LEFT, padx=5)
        
    def _load_available_models(self):
        """Load available trained models"""
        models = []
        
        # Add pretrained models
        pretrained_models = [
            ("YOLOv8 Nano (pretrained)", str(self.project_root / "yolov8n.pt")),
            ("YOLOv8 Medium (pretrained)", str(self.project_root / "yolov8m.pt")),
            ("YOLOv11 Nano (pretrained)", str(self.project_root / "yolo11n.pt")),
        ]
        models.extend(pretrained_models)
        
        # Add trained models from runs
        if self.models_root.exists():
            for model_dir in sorted(self.models_root.iterdir()):
                if model_dir.is_dir() and model_dir.name not in ["predict", "track", "train", "val"]:
                    weights_dir = model_dir / "weights"
                    best_model = weights_dir / "best.pt"
                    last_model = weights_dir / "last.pt"
                    
                    if best_model.exists():
                        models.append((f"[BEST] {model_dir.name}", str(best_model)))
                    elif last_model.exists():
                        models.append((f"[LAST] {model_dir.name}", str(last_model)))
        
        # Update dropdown
        self.model_options = models
        self.model_combo['values'] = [name for name, _ in models]
        
        if models:
            self.model_combo.current(0)
            self._on_model_changed()
            self._update_status(f"Found {len(models)} models")
        else:
            messagebox.showerror("Error", "No models found!")
    
    def _on_model_changed(self, event=None):
        """Handle model selection change"""
        idx = self.model_combo.current()
        if idx >= 0:
            _, model_path = self.model_options[idx]
            self.current_model_path = model_path
            self._update_status(f"Model selected: {Path(model_path).parent.parent.name}")
            
            # Unload previous model
            if self.current_model is not None:
                del self.current_model
            
            try:
                self.current_model = YOLO(model_path)
                self._update_status(f"✓ Model loaded: {Path(model_path).parent.parent.name}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load model: {str(e)}")
                self._update_status("✗ Failed to load model")
    
    def _update_threshold(self, value=None):
        """Update detection thresholds"""
        self.confidence_threshold = self.conf_var.get()
        self.iou_threshold = self.iou_var.get()
        self.conf_label.config(text=f"{self.confidence_threshold:.2f}")
        self.iou_label.config(text=f"{self.iou_threshold:.2f}")
    
    def _toggle_detection(self):
        """Start or stop detection"""
        if not self.running:
            if self.current_model is None:
                messagebox.showwarning("Warning", "Please select and load a model first!")
                return
            
            try:
                camera_idx = int(self.camera_var.get())
                self.camera = CameraFeed(camera_idx)
                self.camera.start()
                self.running = True
                self.start_button.config(text="Stop Detection")
                self.model_combo.config(state="disabled")
                self.camera_spin.config(state="disabled")
                self._update_status("✓ Detection started")
                self._process_frames()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to start camera: {str(e)}")
        else:
            self._stop_detection()
    
    def _stop_detection(self):
        """Stop detection"""
        self.running = False
        if self.camera:
            self.camera.stop()
        self.start_button.config(text="Start Detection")
        self.model_combo.config(state="readonly")
        self.camera_spin.config(state="readonly")
        self._update_status("Detection stopped")
        self.canvas.delete("all")
    
    def _process_frames(self):
        """Main frame processing loop"""
        if not self.running:
            return
        
        frame = self.camera.get_frame()
        if frame is None:
            self.root.after(10, self._process_frames)
            return
        
        # Resize for display
        display_height = 600
        aspect_ratio = frame.shape[1] / frame.shape[0]
        display_width = int(display_height * aspect_ratio)
        frame_resized = cv2.resize(frame, (display_width, display_height))
        
        # Run detection
        try:
            results = self.current_model(
                frame_resized,
                conf=self.confidence_threshold,
                iou=self.iou_threshold,
                verbose=False
            )
            
            # Get detections
            self.detections = []
            annotated_frame = frame_resized.copy()
            
            if results and len(results) > 0:
                result = results[0]
                if result.boxes is not None:
                    for box in result.boxes:
                        self.detections.append({
                            'class': int(box.cls[0]),
                            'confidence': float(box.conf[0]),
                            'coords': box.xyxy[0].cpu().numpy()
                        })
                
                # Annotate frame
                annotated_frame = results[0].plot()
        except Exception as e:
            self._update_status(f"✗ Detection error: {str(e)}")
            annotated_frame = frame_resized
        
        # Display frame
        frame_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)
        photo = ImageTk.PhotoImage(img)
        
        self.canvas.create_image(0, 0, image=photo, anchor='nw')
        self.canvas.image = photo
        
        # Update statistics
        self.frame_count += 1
        current_time = time.time()
        elapsed = current_time - self.last_time
        if elapsed > 1:
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.last_time = current_time
        
        self.fps_label.config(text=f"FPS: {self.fps:.1f}")
        self.detections_label.config(text=f"Detections: {len(self.detections)}")
        
        # Schedule next frame
        self.root.after(10, self._process_frames)
    
    def _update_status(self, message):
        """Update status label"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_label.config(text=f"[{timestamp}] {message}")
    
    def on_closing(self):
        """Handle window closing"""
        if self.running:
            self._stop_detection()
        if self.camera:
            self.camera.stop()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = LiveDashboard(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
