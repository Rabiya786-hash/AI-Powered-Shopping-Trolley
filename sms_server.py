# from flask import Flask, request, jsonify

# app = Flask(__name__)

# @app.route('/sms', methods=['POST'])
# def receive_sms():
#     print("🔹 Received a POST request!")  # Debugging
#     data = request.json  # Get SMS data
    
#     if data:
#         print("📩 Received Data:", data)  # Print full request
#         return jsonify({"status": "received"}), 200
#     else:
#         print("⚠️ No JSON data received!")
#         return jsonify({"error": "No data received"}), 400

# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5000, debug=True)
 
# from flask import Flask, request, jsonify

# app = Flask(__name__)

# @app.route('/sms', methods=['POST'])
# def receive_sms():
#     data = request.json  # Get JSON data from the request
#     sms_text = data.get("message", "")  # Extract SMS content

#     if sms_text:
#         print("📩 Received SMS:", sms_text)  # Debugging output

#     return jsonify({"status": "received"}), 200

# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5000, debug=True)

# from flask import Flask, request, jsonify
# import csv
# import os
# import re
# from datetime import datetime

# app = Flask(__name__)

# TRANSACTION_FILE = "transactions.csv"

# # Ensure CSV file exists with headers
# if not os.path.exists(TRANSACTION_FILE):
#     with open(TRANSACTION_FILE, mode='w', newline='') as file:
#         writer = csv.writer(file)
#         writer.writerow(["UPI_Ref_No", "Timestamp", "Status"])  # Column headers

# def store_transaction(upi_ref_no):
#     """Store UPI transaction in CSV if it's not already present."""
#     # Read existing transactions to prevent duplicates
#     existing_transactions = set()
#     with open(TRANSACTION_FILE, mode='r', newline='') as file:
#         reader = csv.reader(file)
#         next(reader)  # Skip header
#         for row in reader:
#             existing_transactions.add(row[0])  # Store existing UPI Ref Nos

#     if upi_ref_no not in existing_transactions:
#         with open(TRANSACTION_FILE, mode='a', newline='') as file:
#             writer = csv.writer(file)
#             writer.writerow([upi_ref_no, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "unused"])
#         print(f"✅ Stored New Transaction: {upi_ref_no}")
#     else:
#         print(f"⚠️ Duplicate Transaction Ignored: {upi_ref_no}")

# @app.route('/sms', methods=['POST'])
# def receive_sms():
#     """Receive SMS, extract UPI Ref No, and store in CSV."""
#     data = request.json  # Get JSON data
#     sms_text = data.get("text", "")  # Extract SMS content


#     if sms_text:
#         print("📩 Received SMS:", sms_text)  # Debugging output

#         # Extract UPI Reference Number from SMS
#         upi_ref_match = re.search(r'Ref No[^\d]*(\d{12})', sms_text)
#         if upi_ref_match:
#             upi_ref_no = upi_ref_match.group(1)
#             store_transaction(upi_ref_no)  # Save transaction
#         else:
#             print("❌ UPI Ref No Not Found in SMS")

#     return jsonify({"status": "received"}), 200

# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5000, debug=True)

# new code:
from flask import Flask, request, jsonify
import csv
import os
import re
from datetime import datetime

app = Flask(__name__)

TRANSACTION_FILE = "transactions.csv"

# Ensure CSV file exists with headers
if not os.path.exists(TRANSACTION_FILE):
    with open(TRANSACTION_FILE, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["UPI_Ref_No", "Timestamp", "Status"])  # Column headers

def store_transaction(upi_ref_no):
    """Store UPI transaction in CSV if it's not already present."""
    existing_transactions = set()

    # Read existing UPI Ref Nos
    with open(TRANSACTION_FILE, mode='r', newline='') as file:
        reader = csv.reader(file)
        next(reader, None)  # Skip header
        for row in reader:
            if row:
                existing_transactions.add(row[0])

    # Add new if not duplicate
    if upi_ref_no not in existing_transactions:
        with open(TRANSACTION_FILE, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([
                upi_ref_no,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "unused"
            ])
        print(f"✅ Stored New Transaction: {upi_ref_no}")
    else:
        print(f"⚠️ Duplicate Transaction Ignored: {upi_ref_no}")

@app.route('/sms', methods=['POST'])
def receive_sms():
    """Receive SMS, extract UPI Ref No, and store in CSV."""
    data = request.json
    print("🔹 Received a POST request!")
    print("📩 Received Data:", data)

    # Try to extract message from "text" field (Slack template)
    sms_text = data.get("text", "")

    if sms_text:
        print("📝 SMS Content:", sms_text)

        # Extract UPI Reference Number (12-digit)
        upi_ref_match = re.search(r'Ref(?:erence)? No[^\d]*(\d{12})', sms_text, re.IGNORECASE)
        if upi_ref_match:
            upi_ref_no = upi_ref_match.group(1)
            print(f"🔍 Extracted UPI Ref No: {upi_ref_no}")
            store_transaction(upi_ref_no)
        else:
            print("❌ UPI Ref No Not Found in SMS")
    else:
        print("⚠️ No SMS content found in 'text' field")

    return jsonify({"status": "received"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
