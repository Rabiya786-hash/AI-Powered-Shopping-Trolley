function checkSessionState() {
    fetch('/session_state')
      .then(response => response.json())
      .then(data => {
          if (data.state === "locked") {
              // If the overlay doesn't exist yet, create it
              if (!document.getElementById("fraud-overlay")) {
                  let overlay = document.createElement("div");
                  overlay.id = "fraud-overlay";
                  overlay.style.position = "fixed";
                  overlay.style.top = "0";
                  overlay.style.left = "0";
                  overlay.style.width = "100%";
                  overlay.style.height = "100%";
                  overlay.style.backgroundColor = "rgba(0, 0, 0, 0.85)";
                  overlay.style.zIndex = "9999";
                  overlay.style.display = "flex";
                  overlay.style.justifyContent = "center";
                  overlay.style.alignItems = "center";
                  
                  let messageDiv = document.createElement("div");
                  messageDiv.style.padding = "20px";
                  messageDiv.style.background = "#c0392b"; // Deep Red for fraud alert
                  messageDiv.style.color = "#fff";
                  messageDiv.style.fontSize = "24px";
                  messageDiv.style.fontWeight = "bold";
                  messageDiv.style.textAlign = "center";
                  messageDiv.style.borderRadius = "10px";
                  messageDiv.style.boxShadow = "0 0 20px rgba(0,0,0,0.8)";
                  messageDiv.textContent = "🚨 FRAUD DETECTED! SYSTEM LOCKED. PLEASE CONTACT ADMIN IMMEDIATELY.";
                  
                  overlay.appendChild(messageDiv);
                  document.body.appendChild(overlay);
              }
          }
      })
      .catch(err => console.error("Error checking session state:", err));
}

// Poll session state every 2 seconds
setInterval(checkSessionState, 2000);
