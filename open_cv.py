# import cv2
# import torch
# import pandas as pd
# from flask import Flask, Response, jsonify
# from flask_cors import CORS
# import threading
# import time


# # List all available camera indexes
# def check_available_cameras():
#     available_cams = []
#     for i in range(5):  # Check first 5 indexes
#         cap = cv2.VideoCapture(i)
#         if cap.isOpened():
#             available_cams.append(i)
#             cap.release()
#     return available_cams

# available_cams = check_available_cameras()
# print(f"Available cameras: {available_cams}")

# # Attempt to open camera
# # cap = cv2.VideoCapture(0)  # Try the first camera
# cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # Force DirectShow backend

# if not cap.isOpened():
#     print("❌ Camera failed to open! Check if another process is using it.")
#     exit()
# else:
#     print("✅ Camera opened successfully.")
#     cap.release()

# app = Flask(__name__)
# CORS(app)

# # Load the YOLOv5 model
# print("Loading YOLOv5 model...")
# model = torch.hub.load('ultralytics/yolov5', 'yolov5s', force_reload=True)

# # Ensure the camera is properly released before opening
# if 'cap' in globals() and cap.isOpened():
#     print("Releasing previous camera instance...")
#     cap.release()

# # Open the camera with a forced backend (DirectShow for stability)
# cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)

# # Check if the camera opened successfully
# if not cap.isOpened():
#     print("❌ Camera failed to open! Check if another process is using it.")
#     exit()
# else:
#     print("✅ Camera opened successfully inside Flask.")

# # Load item data from Excel
# try:
#     df = pd.read_excel("Book_my.xlsx")
#     if 'Item' not in df.columns or 'Price' not in df.columns:
#         raise ValueError("Excel file must contain 'Item' and 'Price' columns.")
#     item_price_map = dict(zip(df['Item'], df['Price']))  # Optimized lookup
# except Exception as e:
#     print(f"Error loading Excel file: {e}")
#     exit()

# # Store detected items
# detected_items = {}
# frames_without_detection = {}
# max_frames_missing = 10

# # Generate video frames
# def gen_frames():
#     global cap
#     while True:
#         if not cap.isOpened():
#             print("Reinitializing camera...")
#             cap.release()
#             time.sleep(1)  # Small delay before retrying
#             cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # Force DirectShow

#         ret, frame = cap.read()
#         if not ret:
#             print("⚠️ Failed to grab frame. Retrying...")
#             cap.release()
#             continue  # Retry instead of breaking

#         results = model(frame)
#         annotated_frame = results.render()[0].copy()

#         _, buffer = cv2.imencode('.jpg', annotated_frame)
#         frame_bytes = buffer.tobytes()

#         yield (b'--frame\r\n'
#                b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# # API Endpoint: Get Detections
# @app.route('/get-detections', methods=['GET'])
# def get_detections():
#     global detected_items

#     ret, frame = cap.read()
#     if not ret:
#         print("❌ Camera frame not captured.")
#         return jsonify({"error": "Failed to grab frame"})

#     results = model(frame)
#     detected_objects = results.pandas().xyxy[0]
#     current_frame_items = set()

#     for _, row in detected_objects.iterrows():
#         label = row['name']
#         confidence = row['confidence']

#         item_info = df[df['Item'] == label]
#         if not item_info.empty:
#             price = int(item_info.iloc[0]['Price'])  # Convert to int
#             detected_items[label] = price
#             frames_without_detection[label] = 0
#             current_frame_items.add(label)

#     for item in list(detected_items.keys()):
#         if item not in current_frame_items:
#             frames_without_detection[item] += 1
#             if frames_without_detection[item] > max_frames_missing:
#                 del detected_items[item]
#                 del frames_without_detection[item]

#     return jsonify({"items": detected_items})

# # Cleanup on Flask Shutdown
# @app.teardown_appcontext
# def cleanup(exception=None):
#     global cap
#     if cap.isOpened():
#         print("🛑 Releasing camera before shutdown...")
#         cap.release()

# if __name__ == '__main__':
#     app.run(debug=True)
# # The code above defines a Flask application that uses the YOLOv5 model for real-time object detection on a camera feed. The application exposes 
# # an API endpoint /get-detections that returns the detected items and their prices. The detected items are stored in a global dictionary detected_
# # items, and items not detected for a certain number of frames are removed from the list.


# import cv2

# cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # Try forcing DirectShow backend

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         print("❌ Camera frame not captured!")
#         break
#     cv2.imshow("Camera Feed", frame)
    
#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# cap.release()
# cv2.destroyAllWindows()
# The code snippet above opens a camera feed using OpenCV and displays the frames in a window. The camera feed is displayed until the user presses


import cv2
from flask import Flask, Response

app = Flask(__name__)

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # Keep the camera open globally

def generate_frames():
    while True:
        success, frame = cap.read()
        if not success:
            print("❌ Camera frame not captured!")
            break
        else:
            _, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    app.run(debug=True)
# The code snippet above creates a Flask application that streams the camera feed from OpenCV. The camera feed is continuously captured and sent as