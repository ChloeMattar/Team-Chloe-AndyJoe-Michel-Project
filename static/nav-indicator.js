document.addEventListener("DOMContentLoaded", () => {
    const nav = document.querySelector(".nav-links");
    if (!nav) return;

    // Show the line only now, in the same step that starts the slide
    nav.classList.add("line-ready");

    const links = [...nav.querySelectorAll("a")];
    let active = nav.querySelector("a.active");

    // If the template didn't mark a link, match it by URL
    if (!active) {
        active = links.find(link => link.pathname === location.pathname);
        active?.classList.add("active");
    }
    if (!active || !active.offsetWidth) return;

    const storageKey = "matchit-nav-line";
    const previous = JSON.parse(sessionStorage.getItem(storageKey) || "null");
    const current = { left: active.offsetLeft, width: active.offsetWidth };
    sessionStorage.setItem(storageKey, JSON.stringify(current));

    if (!previous || previous.left === current.left) return;

    active.animate(
        [
            { left: `${previous.left - current.left}px`, width: `${previous.width}px` },
            { left: "0px", width: `${current.width}px` }
        ],
        {
            duration: 500,
            easing: "cubic-bezier(0.22, 1, 0.36, 1)",
            pseudoElement: "::after"
        }
    );
});

