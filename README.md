# 🛒 AI-Powered Smart Shopping Trolley

An intelligent self-checkout system that automates shopping using real-time object detection, dynamic billing, fraud detection, and seamless payment integration (UPI + Cash).

---

## 🚀 Overview

The **AI-Powered Smart Shopping Trolley** is designed to eliminate long billing queues by enabling customers to scan and bill items automatically while shopping.

Using **YOLOv5-based object detection**, the system detects products in real-time, updates the bill dynamically, and allows users to complete payment via **QR (UPI)** or **cash with admin verification**.

---

## 🎯 Key Features

* 🧠 **Real-Time Object Detection** using YOLOv5 + OpenCV
* 🧾 **Live Billing System** (auto-updated JSON-based billing)
* 🔒 **Fraud Detection Mechanism** (post-checkout monitoring)
* 💳 **Dual Payment Modes**

  * UPI (QR-based with SMS verification)
  * Cash (Admin PIN verification)
* 📩 **Automated Email Receipts (PDF generation)**
* 📱 **SMS Integration** for payment validation
* 🌐 **Multi-device System** (Laptop + Mobile + Tablet)

---

## 🏗️ System Architecture

| Device    | Role                                     |
| --------- | ---------------------------------------- |
| 💻 Laptop | Runs Flask server + object detection     |
| 📱 Mobile | Camera feed (IP Webcam) + SMS Forwarding |
| 📲 Tablet | User interface (shopping & checkout)     |

---

## 🛠️ Tech Stack

* **Backend:** Flask (Python)
* **Computer Vision:** OpenCV, YOLOv5 (PyTorch)
* **Frontend:** HTML, CSS, JavaScript
* **Database/Storage:** JSON, CSV
* **Other Tools:** FPDF, Pandas

---

## 🔗 Third-Party Integrations

| Tool            | Purpose                               |
| --------------- | ------------------------------------- |
| IP Webcam       | Converts mobile into live camera feed |
| SMS Forwarder   | Sends UPI transaction SMS to server   |
| Google Messages | Helps parse SMS content               |

---

## 📂 Project Structure

```
Trolley_Project/
│-- dynamic_detection.py
│-- run_server.py
│-- sms_server.py
│-- email_send.py
│-- summary.json
│-- transactions.csv
│
├── templates/
│   ├── index.html
│   ├── dynamic_shopping.html
│   ├── verify_payment.html
│
├── static/
│   ├── styles.css
│   ├── index.js
│   ├── dynamic_shopping.js
│   ├── pay.html
│   ├── pay.js
│   ├── pay.css
│   ├── cash_payment_popup.html
```

---

## ⚙️ Setup & Installation

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## ▶️ Running the Project

```bash
# Start Flask server
python run_server.py

# Start object detection
python dynamic_detection.py

# Start SMS server
python sms_server.py
```

Then open in browser:

```
http://<your-laptop-ip>:5000/index.html
```

---

## 🌐 Network Configuration

* Ensure all devices are connected to the **same Wi-Fi network**
* Replace IP in browser with your laptop's local IP
* Example:

  ```
  http://192.168.x.x:5000/index.html
  ```

---

## 🔐 Fraud Detection Logic

* System enters **monitor mode** after checkout
* If a new item is detected → 🚨 Fraud triggered
* UI locks and admin intervention is required

---

## 💳 Payment Flow

### 🔹 UPI Payment

* User scans QR
* Enters transaction ID
* Verified via SMS Forwarder
* Receipt sent via email

### 🔹 Cash Payment

* Admin enters secure PIN
* Receipt generated and sent

---

## 📧 Email & Receipt System

* Dynamic PDF receipts generated using billing data
* Sent via SMTP (email integration)

---

## 🎥 Demo

> Demo video will be added soon.

---

## 👩‍💻 Team Members

* [**Rabiya Gavandi**](https://github.com/Rabiya786-hash)
* **Saniya Shaikh**
* [**Sadiya Bhokare**](https://github.com/sadiyabhokare)
* **Saniya Tamboli**

---

## 💡 Future Improvements

* Mobile app integration
* Barcode + RFID hybrid system
* Cloud-based database
* Real-time analytics dashboard

---

## ⭐ Acknowledgment

This project demonstrates the integration of **AI, IoT, and Web Technologies** to build a smart retail solution.

---

## 📌 Note

Model files (`.pt`) are not included due to size limits.
They can be downloaded separately and placed in the project directory.

---
