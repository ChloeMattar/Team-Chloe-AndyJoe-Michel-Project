// ==============================
// 1. BIOGRAPHY TOGGLE
// ==============================

const biography = document.querySelector("#person-biography");
const biographyToggle = document.querySelector(".biography-toggle");

if (biography && biographyToggle) {

    biography.classList.add("is-collapsed");

    if (biography.scrollHeight > biography.clientHeight) {

        biographyToggle.hidden = false;

        biographyToggle.addEventListener("click", function () {

            const isCollapsed = biography.classList.toggle("is-collapsed");

            biographyToggle.textContent = isCollapsed
                ? "Read more"
                : "Read less";

            biographyToggle.setAttribute("aria-expanded", String(!isCollapsed));
        });

    } else {
        biography.classList.remove("is-collapsed");
    }
}

// ==============================
// 2. FILMOGRAPHY CAROUSEL
// ==============================

const carousel = document.querySelector(".filmography-carousel");

if (carousel) {

    const slides = carousel.querySelectorAll(".filmography-slide");
    const prevButton = carousel.querySelector(".carousel-arrow.prev");
    const nextButton = carousel.querySelector(".carousel-arrow.next");
    const status = carousel.querySelector(".carousel-status");

    let currentIndex = 0;

    carousel.classList.add("is-enhanced");

    function showMovie(index, direction) {

        slides[currentIndex].classList.remove("is-active");

        currentIndex = (index + slides.length) % slides.length;

        carousel.dataset.direction = direction;

        slides[currentIndex].classList.add("is-active");

        if (status) {
            status.textContent =
                slides[currentIndex].querySelector("h3").textContent;
        }
    }

    if (slides.length > 1 && prevButton && nextButton) {

        prevButton.hidden = false;
        nextButton.hidden = false;

        prevButton.addEventListener("click", function () {
            showMovie(currentIndex - 1, "prev");
        });

        nextButton.addEventListener("click", function () {
            showMovie(currentIndex + 1, "next");
        });
    }
}