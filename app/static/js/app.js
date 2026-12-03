/* =========================================================
   QUIZVERSE - GLOBAL JAVASCRIPT
   ========================================================= */
document.addEventListener("DOMContentLoaded", () => {
    /* 1. FLASH MESSAGE HANDLING */
    const flashMessages = document.querySelectorAll(".flash-message");
    flashMessages.forEach((message) => {        
        const dismissDelay = 5000;  // Automatically dismiss notifications after 5 seconds.
        setTimeout(() => {
            message.style.transition = "opacity 0.4s ease, transform 0.4s ease";
            message.style.opacity = "0";
            message.style.transform = "translateY(-10px)";

            setTimeout(() => {
                message.remove();
            }, 400);

        }, dismissDelay);

    });

    /* 2. NAVIGATION ACTIVE STATE */
    const currentPath = window.location.pathname;
    const navigationLinks = document.querySelectorAll(".navbar-nav .nav-link");
    navigationLinks.forEach((link) => {
        const linkPath = new URL(link.href).pathname;
        if (linkPath === currentPath && linkPath !== "/") {
            link.classList.add("active");
        }
        if (linkPath === "/" && currentPath === "/") {
            link.classList.add("active");
        }

    });

    /* 3. BOOTSTRAP TOOLTIPS */
    const tooltipElements = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipElements.forEach((element) => {
        new bootstrap.Tooltip(element);
    });

    /* 4. PREVENT ACCIDENTAL DOUBLE FORM SUBMISSION */
    const forms = document.querySelectorAll('form[data-prevent-double-submit="true"]');
    forms.forEach((form) => {
        form.addEventListener("submit", () => {
            const submitButton = form.querySelector(
                'button[type="submit"], input[type="submit"]'
            );
            if (!submitButton) return;

            submitButton.disabled = true;

            if (submitButton.tagName === "BUTTON") {
                submitButton.dataset.originalText =
                    submitButton.innerHTML;

                submitButton.innerHTML = `<span class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>
                    Please wait...
                `;
            }
        });
    });

    /* 5. BACK TO TOP */
    const backToTop = document.querySelector("#backToTop");
    if (backToTop) {
        window.addEventListener("scroll", () => {
            backToTop.classList.toggle("show", window.scrollY > 350);
        });

        backToTop.addEventListener("click", () => {
            window.scrollTo({top: 0, behavior: "smooth"});
        });
    }
});

