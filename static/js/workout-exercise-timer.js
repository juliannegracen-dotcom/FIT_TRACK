document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-exercise-timer]').forEach(timer => {
        const display = timer.querySelector('[data-timer-display]');
        const status = timer.querySelector('[data-timer-status]');
        const startButton = timer.querySelector('[data-timer-start]');
        const pauseButton = timer.querySelector('[data-timer-pause]');
        const resetButton = timer.querySelector('[data-timer-reset]');
        const initialSeconds = Number.parseInt(timer.dataset.duration, 10);

        if (!display || !status || !startButton || !pauseButton ||
            !resetButton || !Number.isInteger(initialSeconds) || initialSeconds < 0) {
            console.error('An exercise timer is missing valid timer controls or duration.');
            return;
        }

        let remainingSeconds = initialSeconds;
        let endTime = null;
        let intervalId = null;

        function formatTime(totalSeconds) {
            const minutes = Math.floor(totalSeconds / 60);
            const seconds = totalSeconds % 60;
            return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
        }

        function stopInterval() {
            if (intervalId !== null) {
                window.clearInterval(intervalId);
                intervalId = null;
            }
        }

        function renderTime() {
            display.textContent = formatTime(remainingSeconds);
        }

        function updateTimer() {
            remainingSeconds = Math.max(0, Math.ceil((endTime - Date.now()) / 1000));
            renderTime();

            if (remainingSeconds === 0) {
                stopInterval();
                endTime = null;
                timer.classList.add('is-finished');
                status.textContent = "Time's up!";
                startButton.disabled = true;
                pauseButton.disabled = true;
                resetButton.disabled = false;
            }
        }

        startButton.disabled = initialSeconds === 0;
        renderTime();

        startButton.addEventListener('click', () => {
            if (endTime !== null || remainingSeconds === 0) {
                return;
            }

            timer.classList.remove('is-finished');
            endTime = Date.now() + remainingSeconds * 1000;
            intervalId = window.setInterval(updateTimer, 200);
            status.textContent = 'Timer running';
            startButton.disabled = true;
            pauseButton.disabled = false;
            resetButton.disabled = false;
            updateTimer();
        });

        pauseButton.addEventListener('click', () => {
            if (endTime === null) {
                return;
            }

            remainingSeconds = Math.max(0, Math.ceil((endTime - Date.now()) / 1000));
            endTime = null;
            stopInterval();
            renderTime();
            status.textContent = 'Paused';
            startButton.disabled = remainingSeconds === 0;
            pauseButton.disabled = true;
            resetButton.disabled = false;
        });

        resetButton.addEventListener('click', () => {
            stopInterval();
            endTime = null;
            remainingSeconds = initialSeconds;
            timer.classList.remove('is-finished');
            renderTime();
            status.textContent = 'Ready';
            startButton.disabled = initialSeconds === 0;
            pauseButton.disabled = true;
            resetButton.disabled = true;
        });
    });
});
