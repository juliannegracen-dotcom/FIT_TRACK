
document.addEventListener('DOMContentLoaded', () => {

    /* ==========================================
       ELEMENT SELECTORS
    ========================================== */

    const $ = selector => document.querySelector(selector);

    const escapeHTML = value => String(value).replace(/[&<>"']/g, char => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    }[char]));

    /* ==========================================
       EXERCISE LIBRARY
    ========================================== */

    const LIB = {
        Chest: [
            'Bench press',
            'Incline dumbbell press',
            'Push-up',
            'Cable fly',
            'Chest dips'
        ],

        Back: [
            'Deadlift',
            'Barbell row',
            'Pull-up',
            'Lat pulldown',
            'Seated cable row'
        ],

        Legs: [
            'Squat',
            'Romanian deadlift',
            'Leg press',
            'Walking lunges',
            'Calf raise'
        ],

        Shoulders: [
            'Overhead press',
            'Lateral raise',
            'Face pull',
            'Arnold press'
        ],

        Arms: [
            'Biceps curl',
            'Hammer curl',
            'Triceps pushdown',
            'Skull crusher'
        ],

        Core: [
            'Plank',
            'Hanging leg raise',
            'Russian twist',
            'Cable crunch'
        ],

        Cardio: [
            'Treadmill run',
            'Rowing machine',
            'Jump rope',
            'Cycling',
            'Burpees'
        ]
    };

    /* ==========================================
       EXERCISE VIDEO LIBRARY

       PUT YOUR MP4 VIDEOS IN:
       static/videos/exercises/
    ========================================== */

    function getYouTubeEmbedUrl(url) {
        const value = String(url).trim();
        let videoId = null;

        try {
            const parsed = new URL(value);

            if (parsed.hostname === 'youtu.be') {
                videoId = parsed.pathname.slice(1).split('/')[0];
            } else if (
                parsed.hostname === 'www.youtube.com' ||
                parsed.hostname === 'youtube.com' ||
                parsed.hostname === 'm.youtube.com'
            ) {
                videoId = parsed.searchParams.get('v');

                if (!videoId) {
                    const pathMatch = parsed.pathname.match(
                        /^\/(?:embed|shorts|live)\/([a-zA-Z0-9_-]{11})/
                    );
                    videoId = pathMatch ? pathMatch[1] : null;
                }
            }
        } catch (error) {
            return null;
        }

        return /^[a-zA-Z0-9_-]{11}$/.test(videoId)
            ? `https://www.youtube.com/embed/${videoId}?autoplay=1&rel=0`
            : null;
    }

    function isYouTubeUrl(url) {
        return /(?:youtube\.com|youtu\.be)\//i.test(String(url));
    }

    window.openExerciseVideo = (url, title) => {
        const videoDialog = $('#video-dialog');
        const videoTitle = $('#video-title');
        const videoFrame = $('#video-frame');
        const videoFile = $('#video-file');
        const videoError = $('#video-error');
        const embedUrl = getYouTubeEmbedUrl(url);

        if (!videoDialog || !videoFrame || !videoFile) {
            console.error('The exercise video dialog is missing.');
            return;
        }

        videoTitle.textContent = title;
        videoError.hidden = true;
        videoFile.pause();
        videoFile.removeAttribute('src');
        videoFile.hidden = true;
        videoFrame.hidden = true;

        if (embedUrl) {
            videoFrame.src = embedUrl;
            videoFrame.hidden = false;
        } else if (isYouTubeUrl(url)) {
            videoError.textContent = 'This YouTube link is not valid for embedded playback.';
            videoError.hidden = false;
        } else {
            videoFile.src = url;
            videoFile.hidden = false;
        }

        videoDialog.showModal();
    };

    $('#video-dialog-close')?.addEventListener('click', () => {
        $('#video-dialog').close();
    });

    $('#video-dialog')?.addEventListener('close', () => {
        const videoFrame = $('#video-frame');
        const videoFile = $('#video-file');

        videoFrame.src = 'about:blank';
        videoFile.pause();
        videoFile.removeAttribute('src');
        videoFile.load();
    });

    $('#video-dialog')?.addEventListener('click', event => {
        if (event.target === event.currentTarget) {
            event.currentTarget.close();
        }
    });

    const EXERCISE_VIDEOS = {
        'Bench press': 'https://www.youtube.com/shorts/PTzUJkPrrDw',
        'Incline dumbbell press': 'https://www.youtube.com/shorts/8fXfwG4ftaQ',
        'Push-up': 'https://www.youtube.com/shorts/c-lBErfxszs',
        'Cable fly': 'https://www.youtube.com/shorts/3nNSsW9IigQ',
        'Chest dips': 'https://www.youtube.com/shorts/ewtWjmuDbbM',

        'Deadlift': '/static/videos/exercises/deadlift.mp4',
        'Barbell row': '/static/videos/exercises/barbell-row.mp4',
        'Pull-up': '/static/videos/exercises/pull-up.mp4',
        'Lat pulldown': '/static/videos/exercises/lat-pulldown.mp4',
        'Seated cable row': '/static/videos/exercises/seated-cable-row.mp4',

        'Squat': '/static/videos/exercises/squat.mp4',
        'Romanian deadlift': '/static/videos/exercises/romanian-deadlift.mp4',
        'Leg press': '/static/videos/exercises/leg-press.mp4',
        'Walking lunges': '/static/videos/exercises/walking-lunges.mp4',
        'Calf raise': '/static/videos/exercises/calf-raise.mp4',

        'Overhead press': '/static/videos/exercises/overhead-press.mp4',
        'Lateral raise': '/static/videos/exercises/lateral-raise.mp4',
        'Face pull': '/static/videos/exercises/face-pull.mp4',
        'Arnold press': '/static/videos/exercises/arnold-press.mp4',

        'Biceps curl': '/static/videos/exercises/biceps-curl.mp4',
        'Hammer curl': '/static/videos/exercises/hammer-curl.mp4',
        'Triceps pushdown': '/static/videos/exercises/triceps-pushdown.mp4',
        'Skull crusher': '/static/videos/exercises/skull-crusher.mp4',

        'Plank': '/static/videos/exercises/plank.mp4',
        'Hanging leg raise': '/static/videos/exercises/hanging-leg-raise.mp4',
        'Russian twist': '/static/videos/exercises/russian-twist.mp4',
        'Cable crunch': '/static/videos/exercises/cable-crunch.mp4',

        'Treadmill run': '/static/videos/exercises/treadmill-run.mp4',
        'Rowing machine': '/static/videos/exercises/rowing-machine.mp4',
        'Jump rope': '/static/videos/exercises/jump-rope.mp4',
        'Cycling': '/static/videos/exercises/cycling.mp4',
        'Burpees': '/static/videos/exercises/burpees.mp4'
    };

    /* ==========================================
       WORKOUT CATEGORIES
    ========================================== */

    const PLAN_CATS = [
        'Strength',
        'Cardio',
        'HIIT',
        'Flexibility',
        'Mixed'
    ];

    /* ==========================================
       WORKOUT STORAGE

       This preserves the previous localStorage
       behavior.
    ========================================== */

    const STORAGE_KEY = 'workout-plans';

    let plans = [];

    try {
        plans = JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
    } catch (error) {
        plans = [];
    }

    let selectedExercises = new Map();
    let activeCategory = 'All';

    function savePlans() {
        try {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(plans));
        } catch (error) {
            alert('Unable to save workout plans in this browser.');
        }
    }

    /* ==========================================
       REQUIRED HTML ELEMENTS
    ========================================== */

    const out = $('#out');
    const dialog = $('#dlg');
    const exerciseContainer = $('#ex');
    const selectedContainer = $('#sel');
    const categoryContainer = $('#cats');

    if (!out || !dialog || !exerciseContainer ||
        !selectedContainer || !categoryContainer) {
        console.error('Workout HTML elements are missing.');
        return;
    }

    /* ==========================================
       POPULATE CATEGORY SELECTS
    ========================================== */

    ['fc', 'wc'].forEach(id => {
        const select = $('#' + id);

        if (!select) return;

        select.insertAdjacentHTML(
            'beforeend',
            PLAN_CATS.map(category =>
                `<option value="${escapeHTML(category)}">
                    ${escapeHTML(category)}
                </option>`
            ).join('')
        );
    });

    /* ==========================================
       DISPLAY WORKOUT PLANS
    ========================================== */

    function renderPlans() {

        const query = ($('#q')?.value || '').toLowerCase();
        const category = $('#fc')?.value || '';
        const status = $('#fs')?.value || '';

        const filteredPlans = plans.filter(plan => {

            const matchesSearch =
                !query ||
                plan.name.toLowerCase().includes(query) ||
                plan.items.some(item =>
                    item.name.toLowerCase().includes(query)
                );

            const matchesCategory =
                !category || plan.cat === category;

            const matchesStatus =
                !status || plan.status === status;

            return matchesSearch &&
                matchesCategory &&
                matchesStatus;
        });

        if (!filteredPlans.length) {

            out.innerHTML = `
                <div class="empty">
                    <div class="ic">🏋️</div>
                    <h2>No workout plans found</h2>
                    <p class="sub">
                        ${
                            plans.length
                                ? 'Try changing your filters.'
                                : 'You haven’t created a workout plan yet. Start building your fitness routine today!'
                        }
                    </p>
                </div>
            `;

            return;
        }

        const cards = filteredPlans.map((plan, index) => {

            const exercises = plan.items.map(item => `
                <li>
                    <b>${escapeHTML(item.name)}</b>
                    <span>${item.sets} × ${item.reps}</span>
                </li>
            `).join('');

            return `
                <article class="card"
                    style="animation-delay: ${index * 60}ms;">

                    <div style="display:flex;justify-content:space-between;gap:8px">
                        <h3>${escapeHTML(plan.name)}</h3>

                        <span class="tag ${plan.status === 'Completed' ? 'done' : ''}">
                            ${escapeHTML(plan.status)}
                        </span>
                    </div>

                    <span class="sub">
                        ${escapeHTML(plan.cat)},
                        ${plan.items.length} exercises
                    </span>

                    <ul>
                        ${exercises}
                    </ul>

                    <div class="actions">

                        <button class="link"
                            data-toggle="${escapeHTML(plan.id)}">

                            ${plan.status === 'Active'
                                ? 'Mark completed'
                                : 'Reactivate'}

                        </button>

                        <button class="link d"
                            data-delete="${escapeHTML(plan.id)}">
                            Delete
                        </button>

                    </div>

                </article>
            `;
        }).join('');

        out.innerHTML = `<div class="grid">${cards}</div>`;
    }

    /* ==========================================
       DISPLAY EXERCISE CATEGORIES
    ========================================== */

    function renderCategories() {

        categoryContainer.innerHTML = [
            'All',
            ...Object.keys(LIB)
        ].map(category => `
            <button
                class="cat"
                type="button"
                data-category="${escapeHTML(category)}"
                aria-pressed="${category === activeCategory}">

                ${escapeHTML(category)}

            </button>
        `).join('');
    }

    /* ==========================================
       DISPLAY EXERCISE PICKER WITH VIDEOS
    ========================================== */

    function renderPicker() {

        renderCategories();

        const query = ($('#es')?.value || '').toLowerCase();

        let html = '';

        for (const [group, exercises] of Object.entries(LIB)) {

            if (activeCategory !== 'All' &&
                activeCategory !== group) {
                continue;
            }

            exercises.forEach(name => {

                if (query && !name.toLowerCase().includes(query)) {
                    return;
                }

                const selected = selectedExercises.has(name);
                const video = EXERCISE_VIDEOS[name];

                html += `
                    <div
                        class="opt"
                        data-exercise="${escapeHTML(name)}"
                        role="button"
                        tabindex="0"
                        aria-pressed="${selected}">

                        <strong>${escapeHTML(name)}</strong>

                        <small>${escapeHTML(group)}</small>

                        ${
                            video
                                ? `
                                    <button
                                        class="video-label"
                                        type="button"
                                        data-video-url="${escapeHTML(video)}"
                                        data-video-title="${escapeHTML(name)}"
                                        onclick="event.stopPropagation(); window.openExerciseVideo(this.dataset.videoUrl, this.dataset.videoTitle)">
                                        ▶ Watch exercise demonstration
                                    </button>
                                `
                                : `
                                    <div class="video-missing">
                                        Video demonstration coming soon.
                                    </div>
                                `
                        }

                    </div>
                `;
            });
        }

        exerciseContainer.innerHTML = html ||
            '<p class="sub">No exercises found.</p>';

        renderSelectedExercises();
    }

    /* ==========================================
       SELECT / DESELECT EXERCISES
    ========================================== */

    function toggleExercise(name, card) {

        if (selectedExercises.has(name)) {

            selectedExercises.delete(name);

        } else {

            selectedExercises.set(name, {
                sets: 3,
                reps: 10
            });

        }

        if (card) {
            card.setAttribute(
                'aria-pressed',
                selectedExercises.has(name)
            );
        }

        renderSelectedExercises();
    }

    /* ==========================================
       EXERCISE CARD CLICK
    ========================================== */

    exerciseContainer.addEventListener('click', event => {

        // Allow video controls to work normally.
        if (event.target.closest('video')) return;

        const card = event.target.closest('[data-exercise]');

        if (!card) return;

        toggleExercise(card.dataset.exercise, card);
    });

    /* ==========================================
       KEYBOARD EXERCISE SELECTION
    ========================================== */

    exerciseContainer.addEventListener('keydown', event => {

        if (event.target.closest('video')) return;

        if (event.key !== 'Enter' && event.key !== ' ') return;

        const card = event.target.closest('[data-exercise]');

        if (!card) return;

        event.preventDefault();

        toggleExercise(card.dataset.exercise, card);
    });

    /* ==========================================
       SELECTED EXERCISE LIST
    ========================================== */

    function renderSelectedExercises() {

        if (!selectedExercises.size) {

            selectedContainer.innerHTML = `
                <p class="sub">
                    Select exercises to add them to your workout.
                </p>
            `;

            return;
        }

        let html = `
            <h3>Your selection (${selectedExercises.size})</h3>
        `;

        selectedExercises.forEach((values, name) => {

            html += `
                <div class="sr">

                    <span>${escapeHTML(name)}</span>

                    <input
                        type="number"
                        min="1"
                        max="20"
                        value="${values.sets}"
                        data-name="${escapeHTML(name)}"
                        data-field="sets"
                        aria-label="Sets">

                    <input
                        type="number"
                        min="1"
                        max="100"
                        value="${values.reps}"
                        data-name="${escapeHTML(name)}"
                        data-field="reps"
                        aria-label="Repetitions">

                    <button
                        type="button"
                        data-remove="${escapeHTML(name)}"
                        aria-label="Remove exercise">
                        ×
                    </button>

                </div>
            `;
        });

        selectedContainer.innerHTML = html;
    }

    /* ==========================================
       REMOVE SELECTED EXERCISE
    ========================================== */

    selectedContainer.addEventListener('click', event => {

        const button = event.target.closest('[data-remove]');

        if (!button) return;

        selectedExercises.delete(button.dataset.remove);

        const card = exerciseContainer.querySelector(
            `[data-exercise="${CSS.escape(button.dataset.remove)}"]`
        );

        if (card) {
            card.setAttribute('aria-pressed', 'false');
        }

        renderSelectedExercises();
    });

    /* ==========================================
       UPDATE SETS AND REPETITIONS
    ========================================== */

    selectedContainer.addEventListener('change', event => {

        const input = event.target.closest('[data-name]');

        if (!input) return;

        const name = input.dataset.name;
        const field = input.dataset.field;

        const value = Math.max(1, Number(input.value) || 1);

        if (selectedExercises.has(name)) {

            selectedExercises.get(name)[field] = value;

            input.value = value;
        }
    });

    /* ==========================================
       EXERCISE CATEGORY FILTER
    ========================================== */

    categoryContainer.addEventListener('click', event => {

        const button = event.target.closest('[data-category]');

        if (!button) return;

        activeCategory = button.dataset.category;

        renderPicker();
    });

    /* ==========================================
       EXERCISE SEARCH
    ========================================== */

    $('#es')?.addEventListener('input', renderPicker);

    /* ==========================================
       OPEN CREATE WORKOUT MODAL
    ========================================== */

    $('#create')?.addEventListener('click', () => {

        selectedExercises = new Map();

        activeCategory = 'All';

        $('#wn').value = '';
        $('#es').value = '';
        $('#err').textContent = '';

        renderPicker();

        dialog.showModal();
    });

    /* ==========================================
       CLOSE MODAL
    ========================================== */

    $('#cx')?.addEventListener('click', () => {
        dialog.close();
    });

    /* ==========================================
       SAVE WORKOUT
    ========================================== */

    $('#sv')?.addEventListener('click', () => {

        const name = $('#wn').value.trim();

        const error = $('#err');

        if (!name) {

            error.textContent = 'Please enter a workout name.';

            $('#wn').focus();

            return;
        }

        if (!selectedExercises.size) {

            error.textContent = 'Please select at least one exercise.';

            return;
        }

        const category = $('#wc').value;

        const workout = {

            id: Date.now().toString(36),

            name: name,

            cat: category,

            status: 'Active',

            items: [...selectedExercises].map(([exercise, values]) => ({
                name: exercise,
                sets: values.sets,
                reps: values.reps
            }))

        };

        plans.unshift(workout);

        savePlans();

        dialog.close();

        renderPlans();
    });

    /* ==========================================
       COMPLETE / REACTIVATE / DELETE WORKOUT
    ========================================== */

    out.addEventListener('click', event => {

        const toggleButton = event.target.closest('[data-toggle]');
        const deleteButton = event.target.closest('[data-delete]');

        if (toggleButton) {

            const plan = plans.find(
                item => item.id === toggleButton.dataset.toggle
            );

            if (!plan) return;

            plan.status = plan.status === 'Active'
                ? 'Completed'
                : 'Active';

        } else if (deleteButton) {

            plans = plans.filter(
                item => item.id !== deleteButton.dataset.delete
            );

        } else {

            return;
        }

        savePlans();

        renderPlans();
    });

    /* ==========================================
       WORKOUT SEARCH AND FILTERS
    ========================================== */

    $('#q')?.addEventListener('input', renderPlans);

    $('#go')?.addEventListener('click', renderPlans);

    $('#fc')?.addEventListener('change', renderPlans);

    $('#fs')?.addEventListener('change', renderPlans);

    /* ==========================================
       RESET FILTERS
    ========================================== */

    $('#rs')?.addEventListener('click', () => {

        $('#q').value = '';
        $('#fc').value = '';
        $('#fs').value = '';

        renderPlans();
    });

    /* ==========================================
       BACK TO DASHBOARD
    ========================================== */

    $('#back')?.addEventListener('click', () => {

        const dashboardURL = document.body.dataset.dashboardUrl;

        if (dashboardURL) {
            window.location.href = dashboardURL;
        } else {
            window.history.back();
        }
    });

    /* ==========================================
       INITIALIZE WORKOUT PAGE
    ========================================== */

    renderPlans();

    console.log('Workout system initialized successfully.');

});
