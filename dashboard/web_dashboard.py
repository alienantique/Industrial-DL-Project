"""
Lightweight Web-Based Live Detection Dashboard
Built with Flask and OpenCV
Alternative to tkinter for better performance
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from pathlib import Path
import cv2
import numpy as np
from ultralytics import YOLO
import threading
import base64
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
MODELS_ROOT = PROJECT_ROOT / "runs" / "detect"

# Global state
camera = None
current_model = None
current_model_path = None
detection_stats = {
    'fps': 0,
    'detections': 0,
    'status': 'Ready',
    'timestamp': datetime.now().isoformat()
}
detection_config = {
    'confidence': 0.35,
    'iou': 0.6,
    'camera': 0
}

# Available models
available_models = {}


def load_available_models():
    """Load available models from disk"""
    global available_models
    available_models = {}
    
    # Pretrained models
    pretrained = {
        'YOLOv8 Nano (pretrained)': str(PROJECT_ROOT / "yolov8n.pt"),
        'YOLOv8 Medium (pretrained)': str(PROJECT_ROOT / "yolov8m.pt"),
        'YOLOv11 Nano (pretrained)': str(PROJECT_ROOT / "yolo11n.pt"),
    }
    
    for name, path in pretrained.items():
        if Path(path).exists():
            available_models[name] = path
    
    # Trained models
    if MODELS_ROOT.exists():
        for model_dir in sorted(MODELS_ROOT.iterdir()):
            if model_dir.is_dir() and model_dir.name not in ["predict", "track", "train", "val"] + [f"predict{i}" for i in range(50)]:
                weights_dir = model_dir / "weights"
                best_model = weights_dir / "best.pt"
                last_model = weights_dir / "last.pt"
                
                if best_model.exists():
                    available_models[f"[BEST] {model_dir.name}"] = str(best_model)
                elif last_model.exists():
                    available_models[f"[LAST] {model_dir.name}"] = str(last_model)


class CameraThread:
    """Camera capture in background thread"""
    def __init__(self, camera_idx=0):
        self.camera_idx = camera_idx
        self.cap = None
        self.running = False
        self.current_frame = None
        self.thread = None
        self.fps_counter = 0
        self.fps_time = datetime.now()
        self.fps = 0
        
    def start(self):
        """Start camera thread"""
        self.cap = cv2.VideoCapture(self.camera_idx)
        if not self.cap.isOpened():
            raise RuntimeError(f"Cannot open camera {self.camera_idx}")
        self.running = True
        self.thread = threading.Thread(target=self._capture, daemon=True)
        self.thread.start()
        
    def _capture(self):
        """Capture frames continuously"""
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                self.current_frame = frame
                self.fps_counter += 1
                
                # Update FPS every second
                now = datetime.now()
                elapsed = (now - self.fps_time).total_seconds()
                if elapsed >= 1.0:
                    self.fps = self.fps_counter / elapsed
                    self.fps_counter = 0
                    self.fps_time = now
            else:
                import time
                time.sleep(0.01)
    
    def get_frame(self):
        """Get current frame"""
        return self.current_frame
    
    def stop(self):
        """Stop camera"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        if self.cap:
            self.cap.release()


def encode_frame(frame):
    """Encode frame to base64 for web transmission"""
    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
    return base64.b64encode(buffer).decode('utf-8')


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/models', methods=['GET'])
def get_models():
    """Get available models"""
    return jsonify({
        'models': list(available_models.keys()),
        'count': len(available_models)
    })


@app.route('/api/config', methods=['GET', 'POST'])
def config():
    """Get or update detection configuration"""
    global detection_config
    
    if request.method == 'POST':
        data = request.json
        detection_config.update(data)
        return jsonify({'status': 'success'})
    
    return jsonify(detection_config)


@app.route('/api/start', methods=['POST'])
def start_detection():
    """Start detection"""
    global camera, current_model, detection_stats
    
    try:
        data = request.json
        model_name = data.get('model')
        camera_idx = int(data.get('camera', 0))
        
        if model_name not in available_models:
            return jsonify({'error': 'Model not found'}), 400
        
        model_path = available_models[model_name]
        
        # Load model
        current_model = YOLO(model_path)
        
        # Start camera
        camera = CameraThread(camera_idx)
        camera.start()
        
        detection_stats['status'] = f'✓ Running: {model_name}'
        detection_stats['timestamp'] = datetime.now().isoformat()
        
        return jsonify({'status': 'success', 'message': 'Detection started'})
    
    except Exception as e:
        detection_stats['status'] = f'✗ Error: {str(e)}'
        return jsonify({'error': str(e)}), 500


@app.route('/api/stop', methods=['POST'])
def stop_detection():
    """Stop detection"""
    global camera, current_model, detection_stats
    
    if camera:
        camera.stop()
        camera = None
    
    current_model = None
    detection_stats['status'] = 'Stopped'
    detection_stats['timestamp'] = datetime.now().isoformat()
    
    return jsonify({'status': 'success'})


@app.route('/api/frame', methods=['GET'])
def get_frame():
    """Get current frame with detections"""
    global camera, current_model, detection_stats
    
    if camera is None or current_model is None:
        return jsonify({'error': 'Detection not started'}), 400
    
    frame = camera.get_frame()
    if frame is None:
        return jsonify({'error': 'No frame available'}), 400
    
    # Resize for performance
    h, w = frame.shape[:2]
    if w > 1280:
        scale = 1280 / w
        new_h = int(h * scale)
        frame = cv2.resize(frame, (1280, new_h))
    
    # Run detection
    try:
        results = current_model(
            frame,
            conf=detection_config['confidence'],
            iou=detection_config['iou'],
            verbose=False
        )
        
        detection_count = 0
        if results and len(results) > 0:
            result = results[0]
            detection_count = len(result.boxes) if result.boxes is not None else 0
            frame = result.plot()
        
        detection_stats['fps'] = round(camera.fps, 1)
        detection_stats['detections'] = detection_count
        detection_stats['timestamp'] = datetime.now().isoformat()
    
    except Exception as e:
        detection_stats['status'] = f'Error: {str(e)}'
    
    # Encode and return
    frame_encoded = encode_frame(frame)
    return jsonify({
        'frame': frame_encoded,
        'stats': detection_stats
    })


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get detection statistics"""
    return jsonify(detection_stats)


if __name__ == '__main__':
    print("Loading models...")
    load_available_models()
    print(f"Found {len(available_models)} models")
    print("\nStarting dashboard on http://localhost:5000")
    print("Open your browser and navigate to http://localhost:5000")
    
    try:
        app.run(debug=False, host='127.0.0.1', port=5000, threaded=True)
    except KeyboardInterrupt:
        if camera:
            camera.stop()
        print("\nDashboard closed")
