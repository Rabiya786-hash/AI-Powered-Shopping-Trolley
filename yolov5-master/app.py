import cv2
import torch
import pandas as pd
import threading
import time
from flask import Flask, Response, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO
from collections import defaultdict

import sys
import torch

# Add yolov5 repo to Python path
sys.path.append(r'F:\yolov5-master')

# Now import YOLOv5 modules
from yolov5.models.common import DetectMultiBackend  

# Load the model from Trolley_Project folder
model = DetectMultiBackend('F:/Trolley_Project/yolov5s.pt', device='cpu')

print("✅ YOLOv5 Model Loaded Successfully!")

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")




# Initialize camera (using DirectShow backend for Windows)
def initialize_camera():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("❌ Cannot open camera.")
        return None
    print("✅ Camera opened successfully!")
    return cap

cap = initialize_camera()
if cap is None:
    exit()

# Load item data from Excel
try:
    df = pd.read_excel("Book_my.xlsx")
    if 'Item' not in df.columns or 'Price' not in df.columns:
        raise ValueError("Excel file must contain 'Item' and 'Price' columns.")
    # Create a dictionary mapping item names to prices
    item_price_map = dict(zip(df['Item'], df['Price']))
except Exception as e:
    print(f"Error loading Excel file: {e}")
    exit()

# Global variables for detection
detected_items = {}
frames_without_detection = defaultdict(int)
max_frames_missing = 10
lock = threading.Lock()
latest_frame = None

# Thread to continuously capture frames
def capture_frames():
    global latest_frame, cap
    while True:
        if cap is None or not cap.isOpened():
            print("🔄 Reinitializing camera...")
            cap = initialize_camera()
            time.sleep(1)
            continue
        ret, frame = cap.read()
        if ret:
            with lock:
                latest_frame = frame.copy()
        else:
            print("⚠️ Failed to grab frame.")
            time.sleep(0.1)

capture_thread = threading.Thread(target=capture_frames, daemon=True)
capture_thread.start()

# Background thread for detection and emitting via WebSocket
def detect_and_emit():
    global detected_items
    while True:
        time.sleep(2)  # Process every 2 seconds
        with lock:
            if latest_frame is None:
                continue
            frame_copy = latest_frame.copy()
        results = model(frame_copy)
        detected_objects = results.pandas().xyxy[0]
        current_frame_items = set()
        # Process each detection
        for _, row in detected_objects.iterrows():
            label = row['name']
            confidence = row['confidence']
            if label in item_price_map:
                detected_items[label] = int(item_price_map[label])  # Convert to int
                frames_without_detection[label] = 0
                current_frame_items.add(label)
        # Remove items not detected for a while
        for item in list(detected_items.keys()):
            if item not in current_frame_items:
                frames_without_detection[item] += 1
                if frames_without_detection[item] > max_frames_missing:
                    del detected_items[item]
                    del frames_without_detection[item]
        total_price = sum(detected_items.values())
        socketio.emit("detections", {"items": detected_items, "total_price": total_price})

detect_thread = threading.Thread(target=detect_and_emit, daemon=True)
detect_thread.start()

# Video streaming route (for debugging if needed)
def gen_frames():
    while True:
        with lock:
            if latest_frame is None:
                continue
            frame_copy = latest_frame.copy()
        results = model(frame_copy)
        annotated_frame = results.render()[0]
        _, buffer = cv2.imencode('.jpg', annotated_frame)
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@socketio.on("connect")
def handle_connect():
    print("✅ Frontend connected via WebSocket.")

@socketio.on("disconnect")
def handle_disconnect():
    print("❌ Frontend disconnected.")

@app.teardown_appcontext
def cleanup(exception=None):
    global cap
    if cap and cap.isOpened():
        cap.release()
    print("🛑 Camera released on shutdown.")

if __name__ == '__main__':
    socketio.run(app, debug=True)
