document.addEventListener("DOMContentLoaded", function () {
    document.getElementById("onlinePay").addEventListener("click", function () {
        let totalBill = localStorage.getItem("totalBill") || "0";
        window.location.href = `qr_payment.html?bill=${totalBill}`;
    });

    document.getElementById("offlinePay").addEventListener("click", function () {
        window.location.href = "bill_display.html"; 
    });

    document.getElementById("closePopup").addEventListener("click", function () {
        window.location.replace("dynamic_shopping.html");
    });
});
