document.addEventListener("DOMContentLoaded", function () {
    const taglineText = [
        "A Shopping Experience Like Never Before! 🚀",
        "Seamless. Smart. Super Fast. ⏳",
        "Enjoy the Future of Shopping Today! ✨",
        "Scan, Shop & Go! No Waiting in Lines. 🔥"
    ];
    
    let taglineElement = document.getElementById("tagline");
    let index = 0;
    let charIndex = 0;
    let currentText = taglineText[index];
    let typingSpeed = 80; // Speed of typing effect
    let erasingSpeed = 50; // Speed of erasing effect
    let pauseTime = 2000; // Pause time before erasing
    
    function typeTagline() {
        if (charIndex < currentText.length) {
            taglineElement.textContent += currentText.charAt(charIndex);
            charIndex++;
            setTimeout(typeTagline, typingSpeed);
        } else {
            setTimeout(eraseTagline, pauseTime);
        }
    }

    function eraseTagline() {
        if (charIndex > 0) {
            taglineElement.textContent = currentText.substring(0, charIndex - 1);
            charIndex--;
            setTimeout(eraseTagline, erasingSpeed);
        } else {
            index = (index + 1) % taglineText.length;
            currentText = taglineText[index];
            setTimeout(typeTagline, typingSpeed);
        }
    }

    typeTagline(); // Start typing effect on page load
});

function startEffect() {
    let button = document.querySelector(".btn");
    button.innerHTML = "✨ Loading...";
    button.style.transform = "scale(1.2)";
    button.style.transition = "all 0.3s ease-in-out";

    // Call the reset_session endpoint first
    fetch('/reset_session')
      .then(response => response.text())
      .then(data => {
          console.log(data);
          // Now redirect to dynamic_shopping.html
          setTimeout(() => {
              window.location.href = "dynamic_shopping.html";
          }, 500);
      })
      .catch(error => {
          console.error("Error resetting session:", error);
          setTimeout(() => {
              window.location.href = "dynamic_shopping.html";
          }, 500);
      });
}
