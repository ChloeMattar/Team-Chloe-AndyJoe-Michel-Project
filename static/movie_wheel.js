
const wheel = document.getElementById("movie-wheel");
const spinButton = document.getElementById("spin-button");
const spinAgainButton = document.getElementById("spin-again-button");
const showDetailsButton = document.getElementById("show-details-button");

const movieCount = Number(wheel.dataset.count);
const movies = JSON.parse(wheel.dataset.movies);
const sectionAngle = 360 / movieCount;

// Remembers, across the reload, that "Spin Again" removed the previous winner
const ELIMINATION_KEY = "matchit-wheel-elimination";

const colors = [
    "#1f3864",
    "#2e74b5",
    "#593c91",
    "#126fe5",
    "#34495e"
];

let currentWinner = null;

// Position wheel numbers
function positionNumbers(radiusMultiplier) {
    const center = 50;
    const radius = 50 * radiusMultiplier;

    wheel.querySelectorAll("span").forEach(number => {
        const index = Number(number.textContent) - 1;
        const angle = ((index + 0.5) * sectionAngle - 90) * (Math.PI / 180);

        const x = center + Math.cos(angle) * radius;
        const y = center + Math.sin(angle) * radius;

        number.style.left = `${x}%`;
        number.style.top = `${y}%`;
        number.style.transform = "translate(-50%, -50%)";
    });
}

// Show a movie in the "winner" panel.
// textContent (not innerHTML) so a movie title is always treated as text.
function showWinner(movie) {
    const details = document.getElementById("winner-details");
    details.replaceChildren();

    const poster = document.createElement("img");
    poster.src = movie.image;
    poster.alt = `${movie.title} poster`;

    const title = document.createElement("h3");
    title.textContent = movie.title;

    details.append(poster, title);
    document.getElementById("wheel-result").hidden = false;
}

// sessionStorage can be blocked by some browsers: never let that break the wheel
function readEliminationFlag() {
    try {
        const value = sessionStorage.getItem(ELIMINATION_KEY);
        sessionStorage.removeItem(ELIMINATION_KEY);
        return value === "1";
    } catch (error) {
        return false;
    }
}

function setEliminationFlag() {
    try {
        sessionStorage.setItem(ELIMINATION_KEY, "1");
    } catch (error) {
        // Without the flag, the last movie is simply listed normally
    }
}

// Generate wheel numbers and colors
const gradient = [];

for (let i = 1; i <= movieCount; i++) {
    const number = document.createElement("span");

    number.textContent = i;
    wheel.appendChild(number);

    const color = colors[(i - 1) % colors.length];
    const startAngle = (i - 1) * sectionAngle;
    const endAngle = i * sectionAngle;

    gradient.push(`${color} ${startAngle}deg ${endAngle}deg`);
}

// Apply wheel design and initial number positions
wheel.style.background = `conic-gradient(${gradient.join(", ")})`;
positionNumbers(0.6);

// Read the flag once on every load, so it never carries over to a later visit
const cameFromElimination = readEliminationFlag();

// Display the final movie ONLY when "Spin Again" has removed the others.
// A single movie the user has just added stays on the list, untouched.
if (movieCount === 1 && cameFromElimination) {
    const finalMovie = movies[0];

    currentWinner = finalMovie;
    showWinner(finalMovie);

    document.getElementById("final-movie-message").hidden = false;

    const hint = document.querySelector(".wheel-hint");
    if (hint) {
        hint.hidden = true;
    }

    spinButton.hidden = true;
    spinAgainButton.hidden = true;
    showDetailsButton.hidden = false;
}

// Disable spinning if fewer than two movies
if (movieCount < 2) {
    spinButton.disabled = true;
}

// Spin the wheel
spinButton.addEventListener("click", function () {
    if (movieCount < 2 || movies.length !== movieCount) {
        return;
    }

    spinButton.disabled = true;

    const randomRotation = 1800 + Math.floor(Math.random() * 360);
    const finalRotation = randomRotation % 360;

    wheel.style.transform = `rotate(${randomRotation}deg)`;

    setTimeout(function () {
        positionNumbers(0.6);

        // Find the winning movie
        const pointerAngle = (360 - finalRotation) % 360;
        const winningIndex = Math.floor(pointerAngle / sectionAngle);
        const winner = movies[winningIndex];

        if (!winner) {
            spinButton.disabled = false;
            return;
        }

        currentWinner = winner;
        showWinner(winner);

        spinButton.hidden = true;
        spinAgainButton.hidden = false;
        showDetailsButton.hidden = false;
    }, 5000);
});

// Spin Again: remove the previous winner, then reload with the remaining movies
spinAgainButton.addEventListener("click", function () {
    if (!currentWinner) {
        return;
    }

    spinAgainButton.disabled = true;
    setEliminationFlag();
    removeMovie(currentWinner.id);
});

// Open winner movie details
showDetailsButton.addEventListener("click", function () {
    if (currentWinner) {
        window.location.href = `/item/${currentWinner.id}`;
    }
});

// Remove a movie through Flask
function removeMovie(movieId) {
    fetch("/movie-wheel/remove-winner", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ movie_id: movieId })
    })
        .then(response => {
            if (!response.ok) {
                throw new Error("Could not remove movie");
            }

            window.location.reload();
        })
        .catch(error => {
            console.error(error);
            readEliminationFlag();
            spinAgainButton.disabled = false;
        });
}

// Shortcut button: hide it while the wheel itself is on screen
const wheelJump = document.querySelector(".wheel-jump");
const wheelLayout = document.getElementById("your-wheel");

if (wheelJump && wheelLayout && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver(function (entries) {
        const wheelIsVisible = entries[0].isIntersecting;
        wheelJump.classList.toggle("is-hidden", wheelIsVisible);

        // While hidden, keep it out of keyboard focus and screen readers too
        wheelJump.tabIndex = wheelIsVisible ? -1 : 0;
        wheelJump.setAttribute("aria-hidden", String(wheelIsVisible));
    }, { threshold: 0.25 });

    observer.observe(wheelLayout);
}