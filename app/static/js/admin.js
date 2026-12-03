document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.getElementById("adminSidebar");
    const toggle = document.getElementById("sidebarToggle");

    if (sidebar && toggle) {
        toggle.addEventListener("click", () => {
            sidebar.classList.toggle("sidebar-open");
        });

        document.addEventListener("click", (event) => {
            const isMobile = window.innerWidth <= 992;

            if (
                isMobile &&
                sidebar.classList.contains("sidebar-open") &&
                !sidebar.contains(event.target) &&
                !toggle.contains(event.target)
            ) {
                sidebar.classList.remove("sidebar-open");
            }
        });
    }
});

// Flash message auto-dismiss
document.addEventListener("DOMContentLoaded", () => {
    const flashMessages = document.querySelectorAll(".flash-message");

    flashMessages.forEach((message) => {
        setTimeout(() => {
            message.classList.add("flash-hide");

            setTimeout(() => {
                message.remove();
            }, 400);
        }, 4000);
    });
});