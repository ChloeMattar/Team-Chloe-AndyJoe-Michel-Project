/* ==============================
   MOVIE DETAILS — TRAILERS
   Clicking a trailer pill plays it in the embedded player.
   Without this file, the pills simply open YouTube in a new tab.
============================== */

(function () {
    "use strict";

    const frame = document.getElementById("trailer-frame");
    const options = document.querySelectorAll(".trailer-option");

    if (!frame || options.length === 0) {
        return;
    }

    // YouTube video keys only contain letters, numbers, "-" and "_"
    const validKey = /^[A-Za-z0-9_-]{6,20}$/;

    options.forEach(function (option) {
        option.addEventListener("click", function (event) {
            const key = option.dataset.trailerKey;

            if (!key || !validKey.test(key)) {
                return; // let the link open YouTube normally
            }

            event.preventDefault();

            // Play the chosen trailer in the page
            frame.src = `https://www.youtube-nocookie.com/embed/${key}?autoplay=1`;
            frame.title = `${option.dataset.trailerTitle} (YouTube video player)`;

            // Mark the chosen pill as the current one
            options.forEach(function (other) {
                other.classList.remove("is-active");
                other.removeAttribute("aria-current");
            });

            option.classList.add("is-active");
            option.setAttribute("aria-current", "true");
        });
    });
})();