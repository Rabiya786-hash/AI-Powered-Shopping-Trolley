import cv2
import torch
import pandas as pd
from collections import defaultdict
from tabulate import tabulate

# Load YOLOv5 model
print("Loading YOLOv5 model...")
model = torch.hub.load('ultralytics/yolov5', 'yolov5s')

# Initialize webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open camera. Check the connection.")
    exit()

# Load the Excel file with item data
try:
    df = pd.read_excel('Book_my.xlsx')
    if 'Item' not in df.columns or 'Price' not in df.columns:
        raise ValueError("Excel file must contain 'Item' and 'Price' columns.")
except Exception as e:
    print(f"Error loading Excel file: {e}")
    exit()

# Dictionary to store detected items and their counts
detected_items = defaultdict(int)

print("Starting real-time detection...")
while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame.")
        break

    # Perform object detection
    results = model(frame)
    detected_objects = results.pandas().xyxy[0]

    # Process detected objects
    for _, row in detected_objects.iterrows():
        label = row['name']
        item_info = df[df['Item'] == label]
        if not item_info.empty:
            detected_items[label] += 1  # Count occurrences

    # Display annotated frame
    cv2.imshow('YOLOv5 Real-Time Detection', results.render()[0])

    # Exit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
import json

# Build a summary dictionary based on detected_items (a dict of {item: quantity})
summary = {
    "items": [],
    "totalAmount": 0
}
sr = 1
for item, quantity in detected_items.items():
    # Convert values to native Python int
    price_per_item = int(df[df['Item'] == item]['Price'].values[0])
    quantity = int(quantity)
    item_total = price_per_item * quantity
    summary["items"].append({
        "sr": sr,
        "name": item,
        "quantity": quantity,
        "discount": "0",  # Update if you apply discount logic
        "price": int(item_total)
    })
    summary["totalAmount"] += int(item_total)
    sr += 1

# Write summary to summary.json
with open("summary.json", "w") as json_file:
    json.dump(summary, json_file, indent=4)

print("Summary JSON saved to summary.json.")


# Release resources
cap.release()
cv2.destroyAllWindows()


