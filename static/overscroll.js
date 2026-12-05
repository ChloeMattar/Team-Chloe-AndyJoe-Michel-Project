const page = document.querySelector(".container");

if (page) {
    const maxBounce = 35;
    const idleDelay = 120; // no wheel events for this long = gesture over
    const maxHold = 220;   // longest one gesture can keep the page stretched

    let offset = 0;
    let locked = false;    // true = ignore the remaining momentum
    let idleTimer = null;
    let holdTimer = null;

    function render() {
        // Remove the transform completely at rest: any transform on .container
        // (even translate3d(0, 0px, 0)) stops position: fixed working inside it
        page.style.transform = offset === 0 ? "" : `translate3d(0, ${offset}px, 0)`;
    }

    function release() {
        clearTimeout(holdTimer);
        holdTimer = null;

        if (offset === 0) return;

        page.style.transition =
            "transform 450ms cubic-bezier(0.22, 1, 0.36, 1)";
        offset = 0;
        render();
    }

    function endGesture() {
        clearTimeout(idleTimer);
        release();
        locked = false;
    }

    function handleWheel(event) {
        // Ignore pinch-zoom and purely horizontal movement.
        if (event.ctrlKey || event.deltaY === 0) return;

        const atTop = window.scrollY <= 1;
        const atBottom =
            window.innerHeight + window.scrollY >=
            document.documentElement.scrollHeight - 2;

        const pullingPastTop = event.deltaY < 0 && atTop;
        const pushingPastBottom = event.deltaY > 0 && atBottom;

        if (!pullingPastTop && !pushingPastBottom) {
            endGesture();
            return;
        }

        clearTimeout(idleTimer);
        idleTimer = setTimeout(endGesture, idleDelay);

        if (locked) return;

        // Started once per gesture and NOT restarted by later events.
        if (holdTimer === null) {
            holdTimer = setTimeout(() => {
                locked = true;
                release();
            }, maxHold);
        }

        const direction = pullingPastTop ? 1 : -1;
        const movement = Math.min(Math.abs(event.deltaY) * 0.08, 4);

        offset = Math.max(
            -maxBounce,
            Math.min(maxBounce, offset + direction * movement)
        );

        page.style.transition = "none";
        render();
    }

    window.addEventListener("wheel", handleWheel, { passive: true });
    window.addEventListener("blur", endGesture);
}