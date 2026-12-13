document.addEventListener('DOMContentLoaded', () => {
    const dialog = document.getElementById('workout-builder-dialog');
    const form = document.getElementById('workout-builder-form');
    const search = document.getElementById('exercise-search');
    const cards = [...document.querySelectorAll('[data-exercise-card]')];
    const categoryButtons = [...document.querySelectorAll('[data-exercise-category]')];
    const checkboxes = [...document.querySelectorAll('[data-exercise-selection]')];
    const selectedList = document.getElementById('builder-selected-exercises');
    const selectedCount = document.getElementById('builder-selected-count');
    const emptySelection = document.getElementById('builder-empty-selection');
    let activeCategory = 'All';

    if (!dialog || !form || !search || !selectedList || !selectedCount || !emptySelection) {
        console.error('The workout plan builder is missing required elements.');
        return;
    }

    function renderSelectedExercises() {
        selectedList.replaceChildren();
        const selected = checkboxes.filter(checkbox => checkbox.checked);

        selected.forEach(checkbox => {
            const exerciseId = checkbox.value;
            const row = document.createElement('div');
            row.className = 'builder-selected-row';

            const name = document.createElement('strong');
            name.textContent = checkbox.dataset.exerciseName;

            const setsLabel = document.createElement('label');
            setsLabel.textContent = 'Sets';
            const setsInput = document.createElement('input');
            setsInput.type = 'number';
            setsInput.name = `sets_${exerciseId}`;
            setsInput.min = '1';
            setsInput.max = '100';
            setsInput.value = checkbox.dataset.sets || '3';
            setsInput.setAttribute('aria-label', `${checkbox.dataset.exerciseName} sets`);
            setsInput.addEventListener('input', () => {
                checkbox.dataset.sets = setsInput.value;
            });
            setsLabel.append(setsInput);

            const repetitionsLabel = document.createElement('label');
            repetitionsLabel.textContent = 'Reps';
            const repetitionsInput = document.createElement('input');
            repetitionsInput.type = 'number';
            repetitionsInput.name = `repetitions_${exerciseId}`;
            repetitionsInput.min = '0';
            repetitionsInput.max = '1000';
            repetitionsInput.value = checkbox.dataset.repetitions || '12';
            repetitionsInput.setAttribute('aria-label', `${checkbox.dataset.exerciseName} repetitions`);
            repetitionsInput.addEventListener('input', () => {
                checkbox.dataset.repetitions = repetitionsInput.value;
            });
            repetitionsLabel.append(repetitionsInput);

            const removeButton = document.createElement('button');
            removeButton.className = 'builder-remove-exercise';
            removeButton.type = 'button';
            removeButton.textContent = '×';
            removeButton.setAttribute('aria-label', `Remove ${checkbox.dataset.exerciseName}`);
            removeButton.addEventListener('click', () => {
                checkbox.checked = false;
                renderSelectedExercises();
            });

            row.append(name, setsLabel, repetitionsLabel, removeButton);
            selectedList.append(row);
            checkbox.closest('[data-exercise-card]').classList.add('is-selected');
        });

        checkboxes
            .filter(checkbox => !checkbox.checked)
            .forEach(checkbox => checkbox.closest('[data-exercise-card]').classList.remove('is-selected'));

        selectedCount.textContent = String(selected.length);
        emptySelection.hidden = selected.length > 0;
    }

    function filterExercises() {
        const query = search.value.trim().toLocaleLowerCase();
        cards.forEach(card => {
            const matchesCategory =
                activeCategory === 'All' || card.dataset.category === activeCategory;
            const matchesSearch = card.dataset.search.toLocaleLowerCase().includes(query);
            card.hidden = !matchesCategory || !matchesSearch;
        });
    }

    categoryButtons.forEach(button => {
        button.addEventListener('click', () => {
            activeCategory = button.dataset.exerciseCategory;
            categoryButtons.forEach(categoryButton => {
                const active = categoryButton === button;
                categoryButton.classList.toggle('is-active', active);
                categoryButton.setAttribute('aria-pressed', String(active));
            });
            filterExercises();
        });
    });

    search.addEventListener('input', filterExercises);
    checkboxes.forEach(checkbox => {
        checkbox.addEventListener('change', renderSelectedExercises);
    });

    renderSelectedExercises();
    filterExercises();

    if (dialog.dataset.openOnLoad === 'true') {
        dialog.showModal();
    }

    dialog.addEventListener('close', () => {
        const url = new URL(window.location.href);
        if (url.searchParams.has('create')) {
            url.searchParams.delete('create');
            window.history.replaceState({}, '', url);
        }
    });
});
