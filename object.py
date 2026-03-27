import cv2
import torch
import pandas as pd
from collections import defaultdict
from tabulate import tabulate

# Load the YOLOv5 model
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

        # Check if the detected label exists in the Excel database
        item_info = df[df['Item'] == label]
        if not item_info.empty:
            detected_items[label] += 1  # Count occurrences

    # Display annotated frame
    cv2.imshow('YOLOv5 Real-Time Detection', results.render()[0])

    # Exit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()

# Print final summary after quitting
if detected_items:
    summary_list = [{"Item": item, "Quantity": count, "Price (Rs)": df[df['Item'] == item]['Price'].values[0] * count} 
                    for item, count in detected_items.items()]
    total_price = sum(entry["Price (Rs)"] for entry in summary_list)

    print("\nFinal Detected Items Summary:")
    print(tabulate(summary_list, headers="keys", tablefmt="grid"))
    print(f"\nTotal Amount Due: Rs. {total_price}")
else:
    print("\nNo items were detected during the session.")
