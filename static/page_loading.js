/* ==============================
   PAGE LOADING INDICATOR
   Shows a loading bar and "Loading…" when the user submits a form or
   follows a link inside MatchIt, but only if the next page is slow,
   so fast pages don't flicker.
============================== */

(function () {
    "use strict";

    const indicator = document.getElementById("page-loading");

    if (!indicator) {
        return;
    }

    const label = indicator.querySelector(".page-loading-label");
    const DELAY = 300; // milliseconds before the indicator appears

    let timer = null;

    function showLoading() {
        clearTimeout(timer);

        timer = setTimeout(function () {
            indicator.hidden = false;
            label.textContent = "Loading…"; // announced by screen readers (role="status")
            document.body.setAttribute("aria-busy", "true");
        }, DELAY);
    }

    function hideLoading() {
        clearTimeout(timer);
        indicator.hidden = true;
        label.textContent = "";
        document.body.removeAttribute("aria-busy");
    }

    // Any form that loads a new page: search, filters, recommendations, battle…
    document.addEventListener("submit", function (event) {
        const form = event.target;

        // Skip forms that were cancelled (e.g. "Are you sure?" answered No)
        // or that open in another tab
        if (event.defaultPrevented || (form.target && form.target !== "_self")) {
            return;
        }

        showLoading();
    });

    // Links to other MatchIt pages
    document.addEventListener("click", function (event) {
        // Skip clicks another script already handled, and Ctrl/Shift/middle clicks (new tab)
        if (event.defaultPrevented || event.button !== 0 ||
            event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) {
            return;
        }

        const link = event.target.closest("a[href]");

        if (!link || link.hasAttribute("download") ||
            (link.target && link.target !== "_self")) {
            return;
        }

        const url = new URL(link.href, window.location.href);

        // Other websites (YouTube, TMDb, JustWatch) are not MatchIt pages
        if (url.origin !== window.location.origin) {
            return;
        }

        // A jump within the same page (e.g. "Your wheel ↓") loads nothing
        const samePage = url.pathname === window.location.pathname &&
            url.search === window.location.search;

        if (samePage && url.hash) {
            return;
        }

        showLoading();
    });

    // Coming back with the browser's Back button can restore the page
    // exactly as it was left, so make sure the indicator is hidden again
    window.addEventListener("pageshow", hideLoading);
})();