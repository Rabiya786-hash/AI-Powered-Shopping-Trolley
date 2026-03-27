import cv2
import torch
import pandas as pd
from collections import defaultdict
from tabulate import tabulate

# Load the YOLOv5 model
print("Loading YOLOv5 model...")
model = torch.hub.load('ultralytics/yolov5', 'yolov5s')

# Replace with your actual IP webcam feed link
# IP_CAM_URL = 'https://10.158.57.87:8080/video'  # Update with your IP webcam URL
# cap = cv2.VideoCapture(IP_CAM_URL)
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open camera. Check the IP camera URL or connection.")
    exit()

# Load the Excel file with item data
# EXCEL_PATH = r"Book"  # Ensure the path is correct
try:
    df = pd.read_excel("Book_my.xlsx")
    if 'Item' not in df.columns or 'Price' not in df.columns:
        raise ValueError("Excel file must contain 'Item' and 'Price' columns.")
except Exception as e:
    print(f"Error loading Excel file: {e}")
    exit()

# Dictionary to store detected items, prices, and a frame count for tracking
detected_items = {}
frames_without_detection = defaultdict(int)
max_frames_missing = 10  # Number of frames before an item is removed from the list

print("Starting real-time detection...")
while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame. Check the IP camera feed.")
        break

    # Perform object detection
    results = model(frame)

    # Render the results on a writable copy of the frame
    annotated_frame = results.render()[0].copy()

    # Retrieve detected objects and their labels
    detected_objects = results.pandas().xyxy[0]
    current_frame_items = set()  # Track items detected in this frame

    # Loop through each detected object
    for _, row in detected_objects.iterrows():
        label = row['name']
        confidence = row['confidence']

        # Check if the detected label matches an item in the Excel database
        item_info = df[df['Item'] == label]
        if not item_info.empty:
            price = item_info['Price'].values[0]
            detected_items[label] = price
            frames_without_detection[label] = 0  # Reset frame count when item is detected
            current_frame_items.add(label)

            # Draw annotation text on the frame
            text = f"{label}: Rs. {price} ({confidence:.2f})"
            cv2.putText(annotated_frame, text, (int(row['xmin']), int(row['ymin']) - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    # Increment the frame count for items not detected in this frame
    for item in list(detected_items.keys()):
        if item not in current_frame_items:
            frames_without_detection[item] += 1
            # Remove item if it hasn't been seen for max_frames_missing frames
            if frames_without_detection[item] > max_frames_missing:
                del detected_items[item]
                del frames_without_detection[item]

    # Display the frame with annotations
    cv2.imshow('YOLOv5 Real-Time Detection', annotated_frame)

    # Prepare the detected items list for displaying in tabular form
    detected_items_list = [{"Item": item, "Price (Rs)": price} for item, price in detected_items.items()]
    total_price = sum(price for price in detected_items.values())

    # Display the table of detected items and their prices
    print("\nDetected Items Summary:")
    if detected_items_list:
        print(tabulate(detected_items_list, headers="keys", tablefmt="grid"))
    else:
        print("No items detected.")

    print(f"\nTotal Amount Due: Rs. {total_price}")

    # Break loop if 'q' is pressed
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
print("Detection ended. Resources released.")