document.addEventListener("DOMContentLoaded", function () {
    const transactionIdInput = document.getElementById("transaction_id");
    const emailInput = document.getElementById("email");
    const confirmButton = document.getElementById("confirm_button");

    function validateForm() {
        if (transactionIdInput.value.trim() !== "" && emailInput.value.trim() !== "") {
            confirmButton.disabled = false;
            confirmButton.classList.add("enabled");
        } else {
            confirmButton.disabled = true;
            confirmButton.classList.remove("enabled");
        }
    }

    transactionIdInput.addEventListener("input", validateForm);
    emailInput.addEventListener("input", validateForm);
});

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
