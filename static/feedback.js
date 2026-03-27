document.addEventListener("DOMContentLoaded", function () {
    const stars = document.querySelectorAll(".star");
    const ratingValue = document.getElementById("ratingValue");
    const submitButton = document.getElementById("submitFeedback");

    // Handle star rating clicks
    stars.forEach((star) => {
        star.addEventListener("click", function () {
            let rating = this.getAttribute("data-value");
            ratingValue.value = rating;  // Store selected rating

            // Update star visuals based on selected rating
            stars.forEach((s, index) => {
                s.textContent = (index < rating) ? "⭐" : "☆";
            });
        });
    });

    // Add event listener for submit button to show alert and clear the form including stars
    if (submitButton) {
        submitButton.addEventListener("click", function (event) {
            event.preventDefault();  // Prevent default form submission
            alert("Feedback submitted successfully");

            // Clear the form inputs
            const feedbackForm = document.getElementById("feedbackForm");
            if (feedbackForm) {
                feedbackForm.reset();
            } else if (this.form) {
                this.form.reset();
            }
            
            // Manually reset the star elements to their default unselected state
            stars.forEach((star) => {
                star.textContent = "☆";
            });
            // Also clear the hidden rating value
            if (ratingValue) {
                ratingValue.value = "";
            }
        });
    }
});
