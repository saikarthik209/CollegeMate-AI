
document.addEventListener("DOMContentLoaded", function () {

    // Smooth scrolling for navigation links
    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener("click", function (event) {

            const targetId = this.getAttribute("href");

            if (targetId.length > 1) {
                const target = document.querySelector(targetId);

                if (target) {
                    event.preventDefault();

                    target.scrollIntoView({
                        behavior: "smooth"
                    });
                }
            }
        });
    });

    // Feature card hover animation
    const cards = document.querySelectorAll(".feature-card");

    cards.forEach(card => {
        card.addEventListener("mouseenter", function () {
            this.classList.add("active-card");
        });

        card.addEventListener("mouseleave", function () {
            this.classList.remove("active-card");
        });
    });

    // Dynamic footer year
    const footerYear = document.querySelector("#footer-year");

    if (footerYear) {
        footerYear.textContent = new Date().getFullYear();
    }

    console.log("CollegeMate AI JavaScript loaded successfully!");

});
