from flask import Flask, request, render_template, redirect, url_for
import csv
import os
import json
import smtplib
from datetime import datetime
from fpdf import FPDF
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

app = Flask(__name__)

TRANSACTION_FILE = "transactions.csv"
SUMMARY_FILE = "summary.json"
SENDER_EMAIL = "bhokaresadiya@gmail.com"
SENDER_PASSWORD = "bmiu okom tjky qatv"

# Ensure CSV file exists
if not os.path.exists(TRANSACTION_FILE):
    with open(TRANSACTION_FILE, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["UPI_Ref_No", "Timestamp", "Status"])  # Column headers

def fetch_bill_details():
    """Fetch the full bill details from summary.json"""
    if os.path.exists(SUMMARY_FILE):
        with open(SUMMARY_FILE, "r") as file:
            return json.load(file)
    return {"items": [], "totalAmount": 0}  # Return empty bill if file doesn't exist

def generate_receipt(transaction_id):
    """Generate a PDF receipt with full bill details (without ₹ symbol)."""
    bill_data = fetch_bill_details()
    pdf = FPDF()
    pdf.add_page()

    # Use a built-in font
    pdf.set_font("Arial", size=12)

    pdf.cell(200, 10, txt="Payment Confirmation", ln=True, align='C')
    pdf.ln(10)
    pdf.cell(200, 10, txt=f"Transaction ID: {transaction_id}", ln=True)
    pdf.cell(200, 10, txt="Bill Details:", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", size=10)
    pdf.cell(50, 10, txt="Item", border=1)
    pdf.cell(30, 10, txt="Quantity", border=1)
    pdf.cell(30, 10, txt="Discount", border=1)
    pdf.cell(30, 10, txt="Price", border=1)
    pdf.ln()

    for item in bill_data["items"]:
        pdf.cell(50, 10, txt=item["name"], border=1)
        pdf.cell(30, 10, txt=str(item["quantity"]), border=1)
        pdf.cell(30, 10, txt=str(item["discount"]), border=1)
        pdf.cell(30, 10, txt=str(item["price"]), border=1)  # No ₹ symbol
        pdf.ln()

    pdf.cell(140, 10, txt="Total Amount:", border=1)
    pdf.cell(30, 10, txt=str(bill_data["totalAmount"]), border=1)  # No ₹ symbol
    pdf.ln(10)
    pdf.cell(200, 10, txt="Thank you for your purchase!", ln=True, align='C')

    pdf_path = "static/receipt.pdf"
    pdf.output(pdf_path)
    return pdf_path


def send_email(user_email, transaction_id):
    """Send email with the full bill receipt"""
    pdf_path = generate_receipt(transaction_id)
    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = user_email
    msg['Subject'] = "Payment Confirmation & Bill Receipt"

    msg.attach(MIMEText("Your payment was successful. Please find your bill receipt attached.", 'plain'))
    
    with open(pdf_path, "rb") as attachment:
        part = MIMEBase('application', 'octet-stream')
        part.set_payload(attachment.read())
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f"attachment; filename=receipt.pdf")
        msg.attach(part)

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, user_email, msg.as_string())
        server.quit()
        print("✅ Email sent successfully!")
    except Exception as e:
        print(f"❌ Error sending email: {e}")

@app.route('/')
def home():
    return render_template("pay.html")

@app.route('/verify', methods=['POST'])
def verify_payment():
    transaction_id = request.form.get("transaction_id")
    email = request.form.get("email")

    if not transaction_id or not email:
        return "<script>alert('❌ Error: Transaction ID and Email are required!'); window.history.back();</script>"

    transactions = []

    # Read all transactions
    with open(TRANSACTION_FILE, mode='r', newline='') as file:
        reader = csv.reader(file)
        next(reader)  # Skip header
        for row in reader:
            transactions.append(row)

    # Check for transaction match
    for row in transactions:
        if row[0] == transaction_id:
            if row[2] == "unused":
                row[2] = "used"  # Mark as used
                print(f"✅ Transaction Verified: {transaction_id}")

                # Save updated transactions
                with open(TRANSACTION_FILE, mode='w', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow(["UPI_Ref_No", "Timestamp", "Status"])  # Re-write header
                    writer.writerows(transactions)

                # Send email with full bill details
                send_email(email, transaction_id)

                return render_template("verify_payment.html", transaction_id=transaction_id, email=email)

            else:
                return "<script>alert('❌ Error: Transaction already used!'); window.history.back();</script>"

    return "<script>alert('❌ Error: Transaction not found!'); window.history.back();</script>"





    
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
