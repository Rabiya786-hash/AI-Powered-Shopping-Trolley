from flask import Flask, send_from_directory, jsonify, request, send_file
import os
import json
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from fpdf import FPDF
from flask import Flask, render_template


app = Flask(__name__, static_folder=".")



# ---------------------------
# Configuration
ADMIN_PIN = "1234"  # Secure Admin PIN for cash verification (change this!)
SENDER_EMAIL = "bhokaresadiya@gmail.com"
SENDER_PASSWORD = "bmiu okom tjky qatv"
OFFLINE_RECEIPT_PATH = "offline_receipt.pdf"  # New receipt file for offline cash payments
SUMMARY_FILE = "summary.json"  # This file contains the current shopping data
SESSION_STATE_FILE = "session_state.json"  # New file to track session state (optional)
# ---------------------------

@app.route("/")
def index():
    # Reset session state when homepage is loaded
    if os.path.exists(SUMMARY_FILE):
        os.remove(SUMMARY_FILE)
    # Optionally, reset session_state.json if used
    if os.path.exists(SESSION_STATE_FILE):
        os.remove(SESSION_STATE_FILE)
    # Also remove any pause or lock signal files
    for sig in ["pause_signal.txt", "lock_signal.txt", "stop_signal.txt"]:
        sig_path = os.path.join(os.getcwd(), sig)
        if os.path.exists(sig_path):
            os.remove(sig_path)
    return send_from_directory(".", "index.html")

@app.route("/<path:filename>")
def serve_files(filename):
    return send_from_directory(".", filename)

# Endpoint to stop detection (create a pause signal)
@app.route("/stop_detection")
def stop_detection():
    # Instead of completely stopping, we create a pause signal.
    pause_file = os.path.join(os.getcwd(), "pause_signal.txt")
    with open(pause_file, "w") as f:
        f.write("pause")
    return "Detection paused."



# Endpoint to verify Admin PIN (for cash payments)
@app.route("/verify_pin")
def verify_pin():
    entered_pin = request.args.get("pin")
    if entered_pin == ADMIN_PIN:
        return jsonify({"success": True})
    return jsonify({"success": False})

# @app.route("/session_state")
# def session_state():
#     lock_file = os.path.join(os.getcwd(), "lock_signal.txt")
#     if os.path.exists(lock_file):
#         return jsonify({"state": "locked"})
#     else:
#         return jsonify({"state": "active"})


def generate_offline_receipt():
    """
    Generate a fresh PDF receipt using data from summary.json.
    The receipt is formatted in a table with columns: Item Name, Quantity, Discount, Price,
    and includes a Total Amount row.
    """
    if not os.path.exists(SUMMARY_FILE):
        return False, "summary.json not found!"
    
    try:
        with open(SUMMARY_FILE, "r") as file:
            data = json.load(file)
    except Exception as e:
        return False, f"Error reading summary.json: {e}"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    # Title
    pdf.cell(0, 10, txt="Shopping Receipt (Offline)", ln=True, align='C')
    pdf.ln(5)

    # Table Header
    pdf.set_font("Arial", "B", 12)
    pdf.cell(70, 10, "Item Name", border=1, align='C')
    pdf.cell(30, 10, "Quantity", border=1, align='C')
    pdf.cell(30, 10, "Discount", border=1, align='C')
    pdf.cell(30, 10, "Price", border=1, align='C')
    pdf.ln()

    # Table Rows
    pdf.set_font("Arial", "", 12)
    if "items" in data and "totalAmount" in data:
        for item in data["items"]:
            pdf.cell(70, 10, str(item["name"]), border=1)
            pdf.cell(30, 10, str(item["quantity"]), border=1, align='C')
            pdf.cell(30, 10, str(item["discount"]), border=1, align='C')
            pdf.cell(30, 10, str(item["price"]), border=1, align='C')
            pdf.ln()
        pdf.ln(5)
        pdf.set_font("Arial", "B", 12)
        pdf.cell(130, 10, "Total Amount", border=1)
        pdf.cell(30, 10, str(data["totalAmount"]), border=1, align='C')
    else:
        pdf.cell(0, 10, "No valid bill data found!", ln=True)

    try:
        pdf.output(OFFLINE_RECEIPT_PATH)
        return True, OFFLINE_RECEIPT_PATH
    except Exception as e:
        return False, f"Error generating PDF: {e}"

# Endpoint to allow receipt printing (for offline payments)
@app.route("/get_receipt")
def get_receipt():
    success, result = generate_offline_receipt()
    if not success:
        return result, 500
    # Serve the PDF inline (so it opens in the browser and can be printed)
    return send_file(result, as_attachment=False)

# Endpoint to send receipt via email (for offline cash payment)
@app.route("/send_receipt")
def send_receipt():
    customer_email = request.args.get("email")
    if not customer_email:
        return "❌ No email provided!", 400

    success, result = generate_offline_receipt()
    if not success:
        return f"❌ {result}", 500

    receipt_file = result

    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = customer_email
    msg['Subject'] = "Your Shopping Receipt"
    msg.attach(MIMEText("Thank you for shopping with us! Your receipt is attached.", 'plain'))

    try:
        with open(receipt_file, "rb") as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', "attachment; filename=receipt.pdf")
            msg.attach(part)
    except Exception as e:
        return f"❌ Error reading receipt file: {e}", 500

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, customer_email, msg.as_string())
        server.quit()
        # After sending email, we can optionally lock the session by creating the pause signal.
        pause_file = os.path.join(os.getcwd(), "pause_signal.txt")
        with open(pause_file, "w") as f:
            f.write("pause")
        return "Receipt sent successfully!"
    except Exception as e:
        return f"❌ Error sending email: {e}", 500
    

@app.route("/reset_session")
def reset_session():
    # Remove the previous session data
    if os.path.exists(SUMMARY_FILE):
        os.remove(SUMMARY_FILE)
    if os.path.exists(SESSION_STATE_FILE):
        os.remove(SESSION_STATE_FILE)
    for sig in ["pause_signal.txt", "lock_signal.txt", "stop_signal.txt"]:
        sig_path = os.path.join(os.getcwd(), sig)
        if os.path.exists(sig_path):
            os.remove(sig_path)
    return "Session reset successfully!"

@app.route("/session_state")
def session_state():
    lock_file = os.path.join(os.getcwd(), "lock_signal.txt")
    if os.path.exists(lock_file):
        return jsonify({"state": "locked"})
    else:
        return jsonify({"state": "active"})



if __name__ == "__main__":
 app.run(host='0.0.0.0', port=5000, debug=True)
