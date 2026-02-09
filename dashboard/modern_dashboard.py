"""
Modern PyQt5 Live Detection Dashboard
Professional-grade UI with modern design, dark mode, and advanced features
"""

import sys
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
import threading
import queue
from datetime import datetime
import json

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QSlider, QPushButton, QSpinBox, QTabWidget,
    QTableWidget, QTableWidgetItem, QMessageBox, QProgressBar, QGroupBox,
    QGridLayout
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject, QThread
from PyQt5.QtGui import QImage, QPixmap, QFont, QColor, QIcon


class CameraWorker(QObject):
    """Camera capture in separate thread"""
    frame_ready = pyqtSignal(np.ndarray)
    error = pyqtSignal(str)
    
    def __init__(self, camera_idx=0):
        super().__init__()
        self.camera_idx = camera_idx
        self.cap = None
        self.running = False
        
    def run(self):
        """Run camera capture"""
        try:
            self.cap = cv2.VideoCapture(self.camera_idx)
            if not self.cap.isOpened():
                self.error.emit(f"Cannot open camera {self.camera_idx}")
                return
            
            # Set camera properties for better performance
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self.running = True
            
            while self.running:
                ret, frame = self.cap.read()
                if ret:
                    self.frame_ready.emit(frame)
                else:
                    self.running = False
        except Exception as e:
            self.error.emit(str(e))
    
    def stop(self):
        """Stop camera"""
        self.running = False
        if self.cap:
            self.cap.release()


class DetectionWorker(QObject):
    """YOLO inference in separate thread"""
    detection_ready = pyqtSignal(np.ndarray, dict)
    error = pyqtSignal(str)
    
    def __init__(self, model_path, confidence=0.35, iou=0.6):
        super().__init__()
        self.model = None
        self.model_path = model_path
        self.confidence = confidence
        self.iou = iou
        self.running = False
        self.frame_queue = queue.Queue(maxsize=1)
        
    def load_model(self):
        """Load YOLO model"""
        try:
            self.model = YOLO(self.model_path)
        except Exception as e:
            self.error.emit(f"Failed to load model: {str(e)}")
    
    def run(self):
        """Process frames"""
        if self.model is None:
            self.load_model()
        
        self.running = True
        while self.running:
            try:
                frame = self.frame_queue.get(timeout=1)
                results = self.model(frame, conf=self.confidence, iou=self.iou, verbose=False)
                
                if results and len(results) > 0:
                    annotated = results[0].plot()
                    detections = len(results[0].boxes) if results[0].boxes else 0
                    self.detection_ready.emit(annotated, {'count': detections})
                else:
                    self.detection_ready.emit(frame, {'count': 0})
            except queue.Empty:
                continue
            except Exception as e:
                self.error.emit(str(e))
    
    def process_frame(self, frame):
        """Queue frame for processing"""
        try:
            self.frame_queue.put_nowait(frame)
        except queue.Full:
            pass
    
    def update_params(self, confidence, iou):
        """Update detection parameters"""
        self.confidence = confidence
        self.iou = iou
    
    def stop(self):
        """Stop processing"""
        self.running = False


class ModernDashboard(QMainWindow):
    """Modern PyQt5 Detection Dashboard"""
    
    def __init__(self):
        super().__init__()
        self.project_root = Path(__file__).parent.parent
        self.models_root = self.project_root / "runs" / "detect"
        
        # State
        self.current_model_path = None
        self.camera_thread = None
        self.camera_worker = None
        self.detection_thread = None
        self.detection_worker = None
        self.running = False
        self.detection_stats = {'fps': 0, 'detections': 0, 'inference_time': 0}
        self.frame_count = 0
        
        # Initialize UI
        self.init_ui()
        self.load_models()
        self.setup_timers()
        
    def init_ui(self):
        """Initialize user interface"""
        self.setWindowTitle("🎥 YOLO Live Detection Dashboard")
        self.setGeometry(100, 100, 1600, 900)
        self.setStyleSheet(self.get_stylesheet())
        
        # Create central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Left side: Video display
        left_layout = QVBoxLayout()
        self.video_label = QLabel()
        self.video_label.setMinimumSize(800, 600)
        self.video_label.setStyleSheet("background-color: #1e1e1e; border-radius: 8px;")
        self.video_label.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(self.video_label)
        
        # Stats bar under video
        stats_layout = QHBoxLayout()
        
        self.fps_label = self.create_stat_label("FPS: 0", "#00d4ff")
        self.detections_label = self.create_stat_label("Detections: 0", "#ff6b9d")
        self.time_label = self.create_stat_label("Time: 0ms", "#b366ff")
        
        stats_layout.addWidget(self.fps_label)
        stats_layout.addWidget(self.detections_label)
        stats_layout.addWidget(self.time_label)
        left_layout.addLayout(stats_layout)
        
        layout.addLayout(left_layout, 3)
        
        # Right side: Controls
        right_layout = QVBoxLayout()
        right_layout.setSpacing(15)
        
        # Title
        title = QLabel("Detection Controls")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        right_layout.addWidget(title)
        
        # Model selection group
        model_group = self.create_group("Model Selection")
        model_layout = QVBoxLayout()
        
        QLabel("Select Model:").setStyleSheet("color: #888;")
        model_layout.addWidget(QLabel("Select Model:"))
        self.model_combo = QComboBox()
        self.model_combo.setStyleSheet(self.get_combo_stylesheet())
        self.model_combo.currentIndexChanged.connect(self._on_model_changed)
        model_layout.addWidget(self.model_combo)
        
        QLabel("Camera Index:").setStyleSheet("color: #888;")
        model_layout.addWidget(QLabel("Camera Index:"))
        self.camera_spin = QSpinBox()
        self.camera_spin.setRange(0, 10)
        self.camera_spin.setStyleSheet(self.get_spinbox_stylesheet())
        model_layout.addWidget(self.camera_spin)
        
        model_group.setLayout(model_layout)
        right_layout.addWidget(model_group)
        
        # Detection settings group
        settings_group = self.create_group("Detection Settings")
        settings_layout = QVBoxLayout()
        
        # Confidence
        settings_layout.addWidget(QLabel("Confidence Threshold:"))
        conf_layout = QHBoxLayout()
        self.conf_slider = QSlider(Qt.Horizontal)
        self.conf_slider.setRange(0, 100)
        self.conf_slider.setValue(35)
        self.conf_slider.setStyleSheet(self.get_slider_stylesheet())
        self.conf_label = QLabel("0.35")
        self.conf_label.setFont(QFont("Courier", 12, QFont.Bold))
        self.conf_label.setStyleSheet("color: #00d4ff;")
        self.conf_slider.valueChanged.connect(self._on_confidence_changed)
        conf_layout.addWidget(self.conf_slider)
        conf_layout.addWidget(self.conf_label, 0, Qt.AlignRight)
        settings_layout.addLayout(conf_layout)
        
        # IOU
        settings_layout.addWidget(QLabel("IOU Threshold:"))
        iou_layout = QHBoxLayout()
        self.iou_slider = QSlider(Qt.Horizontal)
        self.iou_slider.setRange(0, 100)
        self.iou_slider.setValue(60)
        self.iou_slider.setStyleSheet(self.get_slider_stylesheet())
        self.iou_label = QLabel("0.60")
        self.iou_label.setFont(QFont("Courier", 12, QFont.Bold))
        self.iou_label.setStyleSheet("color: #ff6b9d;")
        self.iou_slider.valueChanged.connect(self._on_iou_changed)
        iou_layout.addWidget(self.iou_slider)
        iou_layout.addWidget(self.iou_label, 0, Qt.AlignRight)
        settings_layout.addLayout(iou_layout)
        
        settings_group.setLayout(settings_layout)
        right_layout.addWidget(settings_group)
        
        # Action buttons group
        buttons_group = self.create_group("Actions")
        buttons_layout = QVBoxLayout()
        
        self.start_button = self.create_button("▶ Start Detection", "#00d4ff", self._start_detection)
        self.stop_button = self.create_button("⏹ Stop Detection", "#ff6b9d", self._stop_detection)
        self.stop_button.setEnabled(False)
        
        buttons_layout.addWidget(self.start_button)
        buttons_layout.addWidget(self.stop_button)
        
        buttons_group.setLayout(buttons_layout)
        right_layout.addWidget(buttons_group)
        
        # Status
        status_group = self.create_group("Status")
        status_layout = QVBoxLayout()
        
        self.status_label = QLabel("Ready to start detection")
        self.status_label.setStyleSheet("color: #888; font-style: italic;")
        self.status_label.setWordWrap(True)
        status_layout.addWidget(self.status_label)
        
        self.progress = QProgressBar()
        self.progress.setStyleSheet(self.get_progress_stylesheet())
        self.progress.setVisible(False)
        status_layout.addWidget(self.progress)
        
        status_group.setLayout(status_layout)
        right_layout.addWidget(status_group)
        
        right_layout.addStretch()
        layout.addLayout(right_layout, 1)
    
    def get_stylesheet(self):
        """Get application stylesheet"""
        return """
        QMainWindow {
            background-color: #0d1117;
        }
        QLabel {
            color: #c9d1d9;
            font-family: 'Segoe UI';
        }
        QGroupBox {
            color: #c9d1d9;
            border: 2px solid #30363d;
            border-radius: 8px;
            margin-top: 10px;
            padding-top: 10px;
            font-weight: bold;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 0 5px;
        }
        QComboBox {
            background-color: #161b22;
            color: #c9d1d9;
            border: 2px solid #30363d;
            border-radius: 6px;
            padding: 6px;
            font-size: 11px;
        }
        QComboBox::drop-down {
            border: none;
        }
        QComboBox::down-arrow {
            image: none;
        }
        QSpinBox {
            background-color: #161b22;
            color: #c9d1d9;
            border: 2px solid #30363d;
            border-radius: 6px;
            padding: 4px;
        }
        """
    
    def get_combo_stylesheet(self):
        return "QComboBox { background-color: #161b22; color: #c9d1d9; border: 2px solid #30363d; border-radius: 6px; padding: 8px; }"
    
    def get_spinbox_stylesheet(self):
        return "QSpinBox { background-color: #161b22; color: #c9d1d9; border: 2px solid #30363d; border-radius: 6px; padding: 6px; }"
    
    def get_slider_stylesheet(self):
        return """
        QSlider::groove:horizontal {
            background-color: #30363d;
            border-radius: 5px;
            height: 6px;
        }
        QSlider::handle:horizontal {
            background-color: #00d4ff;
            border: 2px solid #0d1117;
            width: 16px;
            margin: -5px 0;
            border-radius: 8px;
        }
        QSlider::handle:horizontal:hover {
            background-color: #00e4ff;
        }
        """
    
    def get_progress_stylesheet(self):
        return """
        QProgressBar {
            background-color: #161b22;
            border: 2px solid #30363d;
            border-radius: 6px;
            text-align: center;
            height: 24px;
        }
        QProgressBar::chunk {
            background-color: #00d4ff;
            border-radius: 4px;
        }
        """
    
    def create_group(self, title):
        """Create styled group box"""
        group = QGroupBox(title)
        group.setStyleSheet("QGroupBox { color: #c9d1d9; border: 2px solid #30363d; border-radius: 8px; margin-top: 10px; padding-top: 10px; }")
        return group
    
    def create_button(self, text, color, callback):
        """Create styled button"""
        button = QPushButton(text)
        button.clicked.connect(callback)
        button.setMinimumHeight(40)
        button.setFont(QFont("Segoe UI", 11, QFont.Bold))
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: #0d1117;
                border: none;
                border-radius: 6px;
                padding: 8px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.lighten_color(color)};
            }}
            QPushButton:pressed {{
                background-color: {self.darken_color(color)};
            }}
            QPushButton:disabled {{
                background-color: #30363d;
                color: #666;
            }}
        """)
        return button
    
    def create_stat_label(self, text, color):
        """Create styled stat label"""
        label = QLabel(text)
        label.setFont(QFont("Courier", 10, QFont.Bold))
        label.setStyleSheet(f"color: {color}; background-color: #161b22; border-radius: 4px; padding: 8px;")
        return label
    
    @staticmethod
    def lighten_color(color):
        """Lighten a color"""
        return color[:1] + 'f' + color[2:]
    
    @staticmethod
    def darken_color(color):
        """Darken a color"""
        return color[:1] + '0' + color[2:]
    
    def load_models(self):
        """Load available models"""
        models = []
        
        # Pretrained
        for model in ["yolov8n.pt", "yolov8m.pt", "yolo11n.pt"]:
            path = self.project_root / model
            if path.exists():
                models.append((f"🤖 {model} (Pretrained)", str(path)))
        
        # Trained
        if self.models_root.exists():
            for model_dir in sorted(self.models_root.iterdir()):
                if model_dir.is_dir() and model_dir.name not in ["predict", "track", "train", "val"] + [f"predict{i}" for i in range(50)]:
                    weights = model_dir / "weights"
                    best = weights / "best.pt"
                    last = weights / "last.pt"
                    
                    if best.exists():
                        models.append((f"✅ {model_dir.name} (BEST)", str(best)))
                    elif last.exists():
                        models.append((f"⭐ {model_dir.name} (LAST)", str(last)))
        
        self.model_options = models
        self.model_combo.addItems([name for name, _ in models])
        
        if models:
            self._on_model_changed()
            self._update_status(f"✓ Loaded {len(models)} models")
    
    def _on_model_changed(self):
        """Handle model selection"""
        idx = self.model_combo.currentIndex()
        if idx >= 0 and idx < len(self.model_options):
            _, path = self.model_options[idx]
            self.current_model_path = path
            self._update_status(f"Model selected: {Path(path).stem}")
    
    def _on_confidence_changed(self):
        """Handle confidence change"""
        value = self.conf_slider.value() / 100.0
        self.conf_label.setText(f"{value:.2f}")
        if self.detection_worker:
            self.detection_worker.update_params(value, self.iou_slider.value() / 100.0)
    
    def _on_iou_changed(self):
        """Handle IOU change"""
        value = self.iou_slider.value() / 100.0
        self.iou_label.setText(f"{value:.2f}")
        if self.detection_worker:
            self.detection_worker.update_params(self.conf_slider.value() / 100.0, value)
    
    def _start_detection(self):
        """Start detection"""
        if not self.current_model_path:
            QMessageBox.warning(self, "Warning", "Please select a model first")
            return
        
        try:
            # Start camera
            self.camera_worker = CameraWorker(self.camera_spin.value())
            self.camera_thread = QThread()
            self.camera_worker.moveToThread(self.camera_thread)
            self.camera_thread.started.connect(self.camera_worker.run)
            self.camera_worker.frame_ready.connect(self._on_camera_frame)
            self.camera_worker.error.connect(self._on_camera_error)
            self.camera_thread.start()
            
            # Start detection
            self.detection_worker = DetectionWorker(
                self.current_model_path,
                self.conf_slider.value() / 100.0,
                self.iou_slider.value() / 100.0
            )
            self.detection_thread = QThread()
            self.detection_worker.moveToThread(self.detection_thread)
            self.detection_thread.started.connect(self.detection_worker.run)
            self.detection_thread.started.connect(self.detection_worker.load_model)
            self.detection_worker.detection_ready.connect(self._on_detection_ready)
            self.detection_worker.error.connect(self._on_detection_error)
            self.detection_thread.start()
            
            self.running = True
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.model_combo.setEnabled(False)
            self.camera_spin.setEnabled(False)
            self._update_status("✓ Detection started")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to start detection: {str(e)}")
    
    def _stop_detection(self):
        """Stop detection"""
        self.running = False
        
        if self.detection_worker:
            self.detection_worker.stop()
        if self.detection_thread:
            self.detection_thread.quit()
            self.detection_thread.wait()
        
        if self.camera_worker:
            self.camera_worker.stop()
        if self.camera_thread:
            self.camera_thread.quit()
            self.camera_thread.wait()
        
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.model_combo.setEnabled(True)
        self.camera_spin.setEnabled(True)
        self.video_label.clear()
        self._update_status("Detection stopped")
    
    def _on_camera_frame(self, frame):
        """Handle camera frame"""
        if self.detection_worker and self.running:
            self.detection_worker.process_frame(frame)
    
    def _on_detection_ready(self, frame, stats):
        """Handle detection result"""
        if not self.running:
            return
        
        # Convert frame to display
        h, w = frame.shape[:2]
        aspect = self.video_label.width() / self.video_label.height()
        frame_aspect = w / h
        
        if frame_aspect > aspect:
            new_w = self.video_label.width()
            new_h = int(new_w / frame_aspect)
        else:
            new_h = self.video_label.height()
            new_w = int(new_h * frame_aspect)
        
        frame = cv2.resize(frame, (new_w, new_h))
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        h, w = frame.shape[:2]
        bytes_per_line = 3 * w
        q_image = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(q_image)
        self.video_label.setPixmap(pixmap)
        
        # Update stats
        self.detection_stats['detections'] = stats.get('count', 0)
        self.frame_count += 1
        self.detections_label.setText(f"Detections: {stats.get('count', 0)}")
    
    def _on_camera_error(self, error):
        """Handle camera error"""
        self._update_status(f"✗ Camera error: {error}")
        self._stop_detection()
    
    def _on_detection_error(self, error):
        """Handle detection error"""
        self._update_status(f"✗ Detection error: {error}")
    
    def _update_status(self, message):
        """Update status message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_label.setText(f"[{timestamp}] {message}")
    
    def setup_timers(self):
        """Setup performance monitoring timers"""
        self.fps_timer = QTimer()
        self.fps_timer.timeout.connect(self._update_fps)
        self.fps_timer.start(1000)  # Update every second
    
    def _update_fps(self):
        """Update FPS counter"""
        if self.running:
            self.detection_stats['fps'] = self.frame_count
            self.fps_label.setText(f"FPS: {self.frame_count}")
            self.frame_count = 0
    
    def closeEvent(self, event):
        """Handle window close"""
        if self.running:
            self._stop_detection()
        event.accept()


def main():
    app = QApplication(sys.argv)
    dashboard = ModernDashboard()
    dashboard.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
