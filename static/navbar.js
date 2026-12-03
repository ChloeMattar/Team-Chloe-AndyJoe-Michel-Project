const menuToggle = document.querySelector(".mobile-menu-toggle");
const mobileMenu = document.getElementById("mobile-menu");
menuToggle.addEventListener("click", function () {
    mobileMenu.hidden = !mobileMenu.hidden;
    menuToggle.setAttribute("aria-expanded", !mobileMenu.hidden);
});
document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && !mobileMenu.hidden) {
        mobileMenu.hidden = true;
        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.focus();
    }
});
window.addEventListener("resize", function () {
    if (window.innerWidth >= 900) {
        mobileMenu.hidden = true;
        menuToggle.setAttribute("aria-expanded", "false");
    }
});