document.addEventListener("DOMContentLoaded", function () {
    console.log("DOM fully loaded");  // Debugging step

    const totalAmountElement = document.getElementById("totalAmount");
    const qrContainer = document.getElementById("qrContainer");

    // Read the total amount from the URL query parameter "bill"
    const urlParams = new URLSearchParams(window.location.search);
    let amount = urlParams.get("bill") || "0";

    totalAmountElement.textContent = amount + " Rs";

    // Your UPI ID
    let upiId = "bhokaresadiya@okicici";  // Replace with your actual UPI ID : gavandirabiya1@oksbi

    // Generate the UPI payment link
    let upiURL = `upi://pay?pa=${upiId}&pn=SmartTrolley&tn=SmartTrolley Payment&am=${amount}&cu=INR`;

    // Debugging: Check if the script is running
    console.log("Generating QR Code for:", upiURL);

    // Ensure QR Code script is loaded before generating
    if (typeof QRCode === "undefined") {
        console.error("QRCode library not loaded!");
        return;
    }

    // Clear previous QR code and generate a new one
    qrContainer.innerHTML = "";
    new QRCode(qrContainer, {
        text: upiURL,
        width: 200,
        height: 200
    });

    // Close button
    document.getElementById("closeQR").addEventListener("click", function () {
        window.location.replace("dynamic_shopping.html");
    });

 

document.getElementById("confirmPaymentBtn").addEventListener("click", function () {
    window.location.href = "templates/pay.html";
});
})

    function checkFraud() {
        fetch("/fraud_status")
            .then(response => response.json())
            .then(data => {
                if (data.fraud) {
                    alert("🚨 Fraud detected! System locked. Please contact admin immediately.");
                    document.body.innerHTML = "<h2 style='color: red; text-align: center;'>🚨 FRAUD DETECTED! SYSTEM LOCKED. 🚨</h2>";
                }
            })
            .catch(error => console.error("Error checking fraud status:", error));
    }

    // Run fraud check every 2 seconds
    setInterval(checkFraud, 2000);


