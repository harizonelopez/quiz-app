/* =========================================================
   QUIZVERSE — AUTHENTICATION JAVASCRIPT
========================================================= */
document.addEventListener("DOMContentLoaded", () => {
    // Password visibility toggles
    document.querySelectorAll(".password-toggle").forEach((toggle) => {
        toggle.addEventListener("click", () => {
            const targetId = toggle.dataset.target;
            const passwordInput = document.getElementById(targetId);
            if (!passwordInput) return;

            const isPassword = passwordInput.type === "password";
            passwordInput.type = isPassword ? "text" : "password";

            const icon = toggle.querySelector("i");
            if (icon) {
                icon.classList.toggle("bi-eye", !isPassword);
                icon.classList.toggle("bi-eye-slash", isPassword);
            }

            toggle.setAttribute(
                "aria-label",
                isPassword ? "Hide password" : "Show password"
            );
        });
    });

    // Flash messages: automatically dismiss after 5 seconds
    document.querySelectorAll(".auth-alert").forEach((alert) => {
        setTimeout(() => {
            alert.classList.add("is-hiding");

            setTimeout(() => {
                alert.remove();
            }, 450);
        }, 5000);
    });

});
