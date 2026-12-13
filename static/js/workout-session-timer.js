document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('workout-session-form');
    const display = document.getElementById('session-timer-display');
    const status = document.getElementById('session-timer-status');
    const durationField = document.getElementById('id_duration_minutes');
    const startButton = document.getElementById('session-timer-start');
    const pauseButton = document.getElementById('session-timer-pause');
    const resetButton = document.getElementById('session-timer-reset');

    if (!form || !display || !status || !durationField ||
        !startButton || !pauseButton || !resetButton) {
        console.error('The workout session timer is missing required elements.');
        return;
    }

    let elapsedSeconds = 0;
    let startedAt = null;
    let intervalId = null;
    const initialDuration = durationField.value;

    function formatTime(totalSeconds) {
        const hours = Math.floor(totalSeconds / 3600);
        const minutes = Math.floor((totalSeconds % 3600) / 60);
        const seconds = totalSeconds % 60;
        return [hours, minutes, seconds]
            .map(value => String(value).padStart(2, '0'))
            .join(':');
    }

    function getElapsedSeconds() {
        if (startedAt === null) {
            return elapsedSeconds;
        }
        return elapsedSeconds + Math.floor((Date.now() - startedAt) / 1000);
    }

    function updateTimer() {
        const totalSeconds = getElapsedSeconds();
        display.textContent = formatTime(totalSeconds);
        durationField.value = String(Math.max(1, Math.ceil(totalSeconds / 60)));
    }

    startButton.addEventListener('click', () => {
        if (startedAt !== null) {
            return;
        }
        startedAt = Date.now();
        intervalId = window.setInterval(updateTimer, 250);
        startButton.disabled = true;
        pauseButton.disabled = false;
        resetButton.disabled = false;
        status.textContent = 'Timer running. The elapsed time updates the workout duration.';
        updateTimer();
    });

    pauseButton.addEventListener('click', () => {
        if (startedAt === null) {
            return;
        }
        elapsedSeconds = getElapsedSeconds();
        startedAt = null;
        window.clearInterval(intervalId);
        intervalId = null;
        updateTimer();
        startButton.disabled = false;
        pauseButton.disabled = true;
        status.textContent = 'Timer paused. The elapsed time is saved in workout duration.';
    });

    resetButton.addEventListener('click', () => {
        elapsedSeconds = 0;
        startedAt = null;
        if (intervalId !== null) {
            window.clearInterval(intervalId);
            intervalId = null;
        }
        display.textContent = '00:00:00';
        durationField.value = initialDuration;
        startButton.disabled = false;
        pauseButton.disabled = true;
        resetButton.disabled = true;
        status.textContent = 'Timer reset. Start again when your workout begins.';
    });

    form.addEventListener('submit', () => {
        if (startedAt !== null) {
            elapsedSeconds = getElapsedSeconds();
            startedAt = null;
            window.clearInterval(intervalId);
            intervalId = null;
            updateTimer();
        }
    });
});
