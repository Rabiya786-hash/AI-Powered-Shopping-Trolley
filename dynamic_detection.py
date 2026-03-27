import cv2
import torch
import pandas as pd
import json
import time
import os
import numpy as np
import sys

# Setup
sys.path.insert(0, './yolov5-master')
from models.experimental import attempt_load
from utils.general import check_img_size, non_max_suppression
from utils.torch_utils import select_device

# Load model
weights_path = 'yolov5x.pt'
device = select_device('')  # auto select CPU or GPU
# model = attempt_load(weights_path, map_location=device)
model = attempt_load(weights_path)

model.eval()

# Excel for item mapping
df = pd.read_excel('Book_my.xlsx')
detected_items = {}
REMOVAL_THRESHOLD = 5

# Setup cam
# video_url = "http://192.168.43.147:8080/video"
cap = cv2.VideoCapture(0)

pause_file = "pause_signal.txt"
last_write_time = time.time()

paused = False
warning_count = 0
WARNING_THRESHOLD = 2
final_bill = {}

with open("summary.json", "w") as f:
    json.dump({}, f)

while True:
    ret, frame = cap.read()
    if not ret:
        print("Error reading from camera.")
        break

    img0 = frame.copy()
    img = cv2.resize(img0, (640, 640))
    img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB
    img = np.ascontiguousarray(img)
    img_tensor = torch.from_numpy(img).to(device).float() / 255.0
    img_tensor = img_tensor.unsqueeze(0) if img_tensor.ndimension() == 3 else img_tensor

    with torch.no_grad():
        pred = model(img_tensor)[0]
        pred = non_max_suppression(pred, 0.4, 0.45)[0]

    current_time = time.time()
    pause_file = "pause_signal.txt"

    if os.path.exists(pause_file):
        if not paused:
            paused = True
            try:
                with open("summary.json", "r") as f:
                    final_bill = json.load(f)
            except:
                final_bill = {"items": [], "totalAmount": 0}
            print("⏸️ Paused: Monitoring Mode Activated.")
    else:
        paused = False
        warning_count = 0

    current_frame_labels = set()
    if pred is not None and len(pred):
        
        for *xyxy, conf, cls in pred:
          
            label = model.names[int(cls)]

    # Draw rectangle (bounding box)
            xyxy = list(map(int, xyxy))  # convert to int
            cv2.rectangle(frame, (xyxy[0], xyxy[1]), (xyxy[2], xyxy[3]), (0, 255, 0), 2)

    # Draw label text
            cv2.putText(frame, label, (xyxy[0], xyxy[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
 
            label = model.names[int(cls)]
            if label in df['Item'].values:
                current_frame_labels.add(label)

    if not paused:
        for label in current_frame_labels:
            detected_items[label] = current_time
    else:
        baseline_items = set(item['name'] for item in final_bill.get("items", []))
        new_items = current_frame_labels - baseline_items
        if new_items:
            warning_count += 1
            print("⚠️ Warning: New item(s) detected after bill finalized:", new_items)
            if warning_count > WARNING_THRESHOLD:
                print("🚨 Fraud detected! System locked.")
                with open("lock_signal.txt", "w") as f:
                    f.write("locked")
                break

    if not paused:
        for label in list(detected_items.keys()):
            if current_time - detected_items[label] > REMOVAL_THRESHOLD:
                del detected_items[label]

    # Display
    for i, label in enumerate(current_frame_labels):
        cv2.putText(frame, label, (10, 30 + i * 25), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    cv2.imshow("Dynamic Detection", frame)

    # Save summary every second
    if not paused and (current_time - last_write_time >= 1):
        summary = {"items": [], "totalAmount": 0}
        sr = 1
        for label in detected_items:
            price = int(df[df['Item'] == label]['Price'].values[0])
            summary["items"].append({
                "sr": sr,
                "name": label,
                "quantity": 1,
                "discount": "0",
                "price": price
            })
            summary["totalAmount"] += price
            sr += 1
        with open("summary.json", "w") as f:
            json.dump(summary, f, indent=4)
        last_write_time = current_time

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("✅ Detection Ended.")

if os.path.exists(pause_file):
    os.remove(pause_file)
