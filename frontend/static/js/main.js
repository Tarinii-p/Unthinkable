// Dismiss flash messages automatically after 5 seconds
document.addEventListener("DOMContentLoaded", function () {
    setTimeout(() => {
        let alerts = document.querySelectorAll(".alert");
        alerts.forEach((alert) => {
            if (alert.classList.contains("show")) {
                alert.classList.remove("show");
                alert.classList.add("fade");
                setTimeout(() => alert.remove(), 500);
            }
        });
    }, 5000);

    // Additional JS can be added here
});

// Utility functions can also be added here if needed
