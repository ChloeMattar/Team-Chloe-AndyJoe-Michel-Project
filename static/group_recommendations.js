const participants = document.querySelectorAll(".participant-card");

participants.forEach(participant => {
    const checkboxes = participant.querySelectorAll('input[type="checkbox"]');

    function updateSelection() {
        const selectedCount = participant.querySelectorAll(
            'input[type="checkbox"]:checked'
        ).length;

        checkboxes.forEach(checkbox => {
            checkbox.disabled = selectedCount >= 3 && !checkbox.checked;
        });
    }

    checkboxes.forEach(checkbox => {
        checkbox.addEventListener("change", updateSelection);
    });

    updateSelection();
});