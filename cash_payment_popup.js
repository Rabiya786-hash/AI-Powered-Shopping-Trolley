document.addEventListener("DOMContentLoaded", function() {
    // Nothing to do on load; functions will trigger on button clicks.
  });
  
  function verifyPin() {
    const enteredPin = document.getElementById("adminPinInput").value;
    fetch(`/verify_pin?pin=${enteredPin}`)
      .then(response => response.json())
      .then(data => {
        if (data.success) {
          // Show email section if PIN is correct
          document.getElementById("emailSection").style.display = "block";
        } else {
          alert("Incorrect PIN! Try again.");
        }
      })
      .catch(error => {
        console.error("Error verifying PIN:", error);
        alert("Error verifying PIN. Please try again.");
      });
  }
  
  function sendReceipt() {
    const email = document.getElementById("customerEmail").value;
    if (!email) {
        alert("Please enter a valid email address.");
        return;
    }

    fetch(`/send_receipt?email=${encodeURIComponent(email)}`)
        .then(response => response.text())
        .then(data => {
            alert("Receipt sent successfully!");
            // Redirect to verify_payment.html after successful email receipt
            window.location.href = "/templates/verify_payment.html";  
        })
        .catch(error => {
            console.error("Error sending receipt:", error);
            alert("Error sending receipt. Please try again.");
        });
}


  function checkSessionState() {
    fetch('/session_state')
      .then(response => response.json())
      .then(data => {
        if (data.state === "locked") {
            // Disable all action buttons and show a warning message
            document.querySelector('.actions').innerHTML = "";
        
            let warningDiv = document.createElement("div");
            warningDiv.style.padding = "20px";
            warningDiv.style.background = "#b71c1c"; // Deep Red for critical alert
            warningDiv.style.color = "#fff";
            warningDiv.style.fontSize = "20px";
            warningDiv.style.fontWeight = "bold";
            warningDiv.style.textAlign = "center";
            warningDiv.style.borderRadius = "8px";
            warningDiv.style.boxShadow = "0px 0px 15px rgba(183, 28, 28, 0.8)";
            warningDiv.textContent = "🚨 Fraud detected! System locked. Please contact admin immediately.";
        
            document.querySelector('.container').appendChild(warningDiv);
        }
        
      })
      .catch(err => console.error("Error checking session state:", err));
}

// Poll session state every 2 seconds
setInterval(checkSessionState, 2000);