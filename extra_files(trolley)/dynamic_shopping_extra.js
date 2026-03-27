document.addEventListener("DOMContentLoaded", function() {
    // Poll the JSON file every 2 seconds
    setInterval(fetchSummary, 2000);
});

function fetchSummary() {
    // Use a cache-buster to ensure we get the latest file
    const url = "summary.json?t=" + new Date().getTime();
    fetch(url, { cache: "no-cache" })
        .then(response => {
            if (!response.ok) {
                throw new Error("Network response was not ok: " + response.statusText);
            }
            return response.json();
        })
        .then(data => {
            updateTable(data);
        })
        .catch(err => console.error("Error fetching data:", err));
}

function updateTable(data) {
    const cartTable = document.getElementById("cartTable");
    cartTable.innerHTML = ""; // Clear existing rows
    
    data.items.forEach(item => {
        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${item.sr}</td>
            <td>${item.name}</td>
            <td>${item.quantity}</td>
            <td>${item.discount}</td>
            <td>${item.price} Rs</td>
        `
        cartTable.appendChild(row);
    });
    
    // Update total amount display and store the current total in localStorage
    document.getElementById("totalAmount").textContent = data.totalAmount + " Rs";
    localStorage.setItem("totalBill", data.totalAmount);
}

document.getElementById("onlinePay").addEventListener("click", function () {
    let totalBill = localStorage.getItem("totalBill") || "0";
    window.location.href = `qr_payment.html?bill=${totalBill}`;
});
