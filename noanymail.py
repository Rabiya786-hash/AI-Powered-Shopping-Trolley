# // qr_payment.js

# document.addEventListener("DOMContentLoaded", function () {
#     const totalAmountElement = document.getElementById("totalAmount");
#     const qrCodeElement = document.getElementById("qrCode");
#     const confirmBtn = document.getElementById("confirmPaymentBtn");
    
#     const urlParams = new URLSearchParams(window.location.search);
#     let amount = urlParams.get("bill") || "0";
#     totalAmountElement.textContent = amount + " Rs";
    
#     let upiId = "kaishbhokare4-1@okaxis";
#     let upiURL = `upi://pay?pa=${upiId}&pn=SmartTrolley&am=${amount}&cu=INR`;
#     let encodedUPIURL = encodeURIComponent(upiURL);
#     let qrData = `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${encodedUPIURL}`;
#     qrCodeElement.src = qrData;
    
#     document.getElementById("closeQR").addEventListener("click", function () {
#         window.location.replace("popup.html");
#     });

#     if (confirmBtn) {
#         confirmBtn.addEventListener("click", function() {
#             const popup = document.createElement("div");
#             popup.classList.add("popup-container");
#             popup.innerHTML = `
#                 <div class="popup-content">
#                     <h3>Enter Payment Details</h3>
#                     <label for="transactionId">Transaction ID:</label>
#                     <input type="text" id="transactionId" required>
#                     <label for="email">Email:</label>
#                     <input type="email" id="email" required>
#                     <button id="submitPayment">Submit</button>
#                     <button id="cancelPopup">Cancel</button>
#                 </div>
#             `;
#             document.body.appendChild(popup);
            
#             document.getElementById("cancelPopup").addEventListener("click", function() {
#                 popup.remove();
#             });
            
#             document.getElementById("submitPayment").addEventListener("click", function() {
#                 const transactionId = document.getElementById("transactionId").value;
#                 const email = document.getElementById("email").value;
                
#                 if (transactionId && email) {
#                     fetch('/verify_payment', {
#                         method: 'POST',
#                         headers: { 'Content-Type': 'application/json' },
#                         body: JSON.stringify({ transaction_id: transactionId, email: email, amount: amount, items: [] })
#                     })
#                     .then(response => response.json())
#                     .then(data => {
#                         alert(data.message);
#                         popup.remove();
#                     })
#                     .catch(error => console.error('Error:', error));
#                 } else {
#                     alert("Please enter all details.");
#                 }
#             });
#         });
#     }
# });