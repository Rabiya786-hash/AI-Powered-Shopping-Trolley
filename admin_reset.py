import csv

TRANSACTION_FILE = "transactions.csv"

def reset_transaction(upi_ref_no):
    """Reset a used UPI Ref No back to 'unused' (admin function)."""
    transactions = []

    # Read all transactions
    with open(TRANSACTION_FILE, mode='r', newline='') as file:
        reader = csv.reader(file)
        next(reader)  # Skip header
        for row in reader:
            if row[0] == upi_ref_no:
                row[2] = "unused"  # Reset to unused
                print(f"🔄 Transaction {upi_ref_no} has been reset to 'unused'.")
            transactions.append(row)

    # Save updated transactions
    with open(TRANSACTION_FILE, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["UPI_Ref_No", "Timestamp", "Status"])  # Re-write header
        writer.writerows(transactions)

# Example usage
if __name__ == "__main__":
    upi_ref = input("Enter UPI Ref No to reset: ")
    reset_transaction(upi_ref)
