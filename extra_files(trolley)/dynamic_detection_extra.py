import cv2
import torch
import pandas as pd
import json
import time
import os

# Load the YOLOv5 model
print("Loading YOLOv5 model...")
model = torch.hub.load('ultralytics/yolov5', 'yolov5s')

# Open the webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Cannot open camera. Check the connection.")
    exit()

# Load item data from Excel
try:
    df = pd.read_excel('Book_my.xlsx')
    if 'Item' not in df.columns or 'Price' not in df.columns:
        raise ValueError("Excel file must contain 'Item' and 'Price' columns.")
except Exception as e:
    print(f"Error loading Excel file: {e}")
    exit()

detected_items = {}  # {label: last_detection_time}
REMOVAL_THRESHOLD = 5  # seconds
last_write_time = time.time()

# Clear summary.json once at startup
with open("summary.json", "w") as f:
    json.dump({}, f)

print("Starting dynamic detection... (Press 'q' to quit)")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame.")
        break

    results = model(frame)
    detections = results.pandas().xyxy[0]
    current_time = time.time()

    # Build set of detected labels
    current_frame_labels = set()
    for _, row in detections.iterrows():
        label = row['name']
        if not df[df['Item'] == label].empty:
            current_frame_labels.add(label)

    for label in current_frame_labels:
        detected_items[label] = current_time

    # Remove items not detected recently
    for label in list(detected_items.keys()):
        if current_time - detected_items[label] > REMOVAL_THRESHOLD:
            del detected_items[label]

    # **Check for stop signal (absolute path)**
    stop_file = os.path.join(os.getcwd(), "stop_signal.txt")
    if os.path.exists(stop_file):
        print("🛑 Stop signal received! Exiting detection...")
        break

    cv2.imshow("Dynamic Detection", results.render()[0])

    # Update summary.json every second
    if current_time - last_write_time >= 1:
        summary = {"items": [], "totalAmount": 0}
        sr = 1
        for label in detected_items.keys():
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
print("Dynamic detection ended.")

# Clean up: remove stop signal file if exists
if os.path.exists(stop_file):
    os.remove(stop_file)
