document.addEventListener('DOMContentLoaded', function() {
    fetch('summary.json')
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok.');
            }
            return response.json();
        })
        .then(data => {
            const cartTable = document.getElementById('cartTable');
            cartTable.innerHTML = ""; // Clear any existing rows

            data.items.forEach((item, index) => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${index + 1}</td>
                    <td>${item.name}</td>
                    <td>${item.quantity}</td>
                    <td>${item.discount}</td>
                    <td>${item.price} Rs</td>
                    <td><button onclick="removeItem(${index})">Remove</button></td>
                `;
                cartTable.appendChild(tr);
            });

            document.getElementById('totalAmount').innerText = data.totalAmount + " Rs";
        })
        .catch(error => {
            console.error('Error fetching summary:', error);
        });
});

function removeItem(index) {
    // This function can later be expanded to remove items dynamically.
    console.log("Removing item at index:", index);
}
