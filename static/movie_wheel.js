
const wheel = document.getElementById("movie-wheel");
const spinButton = document.getElementById("spin-button");
const spinAgainButton = document.getElementById("spin-again-button");
const showDetailsButton = document.getElementById("show-details-button");

const movieCount = Number(wheel.dataset.count);
const movies = JSON.parse(wheel.dataset.movies);
const sectionAngle = 360 / movieCount;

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

// Display the final movie when only one remains
if (movieCount === 1) {
    const finalMovie = movies[0];

    currentWinner = finalMovie;

    document.getElementById("winner-details").innerHTML = `
        <img src="${finalMovie.image}" alt="${finalMovie.title} poster">
        <h3>${finalMovie.title}</h3>
    `;

    document.getElementById("wheel-result").hidden = false;
    document.getElementById("final-movie-message").hidden = false;

    spinButton.hidden = true;
    spinAgainButton.hidden = true;
    showDetailsButton.hidden = false;

    setTimeout(() => removeMovie(finalMovie.id), 5000);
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

        document.getElementById("winner-details").innerHTML = `
            <img src="${winner.image}" alt="${winner.title} poster">
            <h3>${winner.title}</h3>
        `;

        document.getElementById("wheel-result").hidden = false;

        spinButton.hidden = true;
        spinAgainButton.hidden = false;
        showDetailsButton.hidden = false;
    }, 5000);
});

// Spin Again: remove the previous winner
spinAgainButton.addEventListener("click", function () {
    if (!currentWinner) {
        return;
    }

    spinAgainButton.disabled = true;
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
        spinAgainButton.disabled = false;
    });
}
