(() => {
    const fallbackVideos = {
        'Bench press': 'https://www.youtube.com/shorts/PTzUJkPrrDw',
        'Incline dumbbell press': 'https://www.youtube.com/shorts/8fXfwG4ftaQ',
        'Push-up': 'https://www.youtube.com/shorts/c-lBErfxszs',
        'Cable fly': 'https://www.youtube.com/shorts/3nNSsW9IigQ',
        'Chest dips': 'https://www.youtube.com/shorts/ewtWjmuDbbM'
    };

    function getYouTubeEmbedUrl(url) {
        const match = url.match(
            /(?:youtube\.com\/(?:watch\?v=|shorts\/)|youtu\.be\/)([a-zA-Z0-9_-]{11})/
        );
        return match
            ? `https://www.youtube.com/embed/${match[1]}?autoplay=1&rel=0`
            : null;
    }

    document.addEventListener('DOMContentLoaded', () => {
        const dialog = document.getElementById('exercise-video-dialog');
        const title = document.getElementById('exercise-video-title');
        const video = document.getElementById('exercise-video-file');
        const frame = document.getElementById('exercise-video-frame');
        const errorMessage = document.getElementById('exercise-video-error');
        const closeButton = document.getElementById('exercise-video-close');
        const buttons = [...document.querySelectorAll('[data-exercise-video]')];

        if (!dialog || !title || !video || !frame || !errorMessage || !closeButton) {
            console.error('The exercise video dialog is missing required elements.');
            return;
        }

        function stopMedia() {
            frame.src = 'about:blank';
            frame.hidden = true;
            video.pause();
            video.removeAttribute('src');
            video.load();
            video.hidden = true;
            errorMessage.hidden = true;
        }

        buttons.forEach(button => {
            const exerciseName = button.dataset.exerciseName;
            const videoUrl = button.dataset.videoUrl || fallbackVideos[exerciseName] || '';

            if (!videoUrl) {
                button.title = 'No demonstration video has been uploaded for this exercise yet.';
            }

            button.addEventListener('click', () => {
                title.textContent = `${exerciseName} video demonstration`;
                errorMessage.hidden = true;
                stopMedia();

                if (!videoUrl) {
                    errorMessage.textContent =
                        'No demonstration video has been uploaded for this exercise yet.';
                    errorMessage.hidden = false;
                    dialog.showModal();
                    return;
                }

                const embedUrl = getYouTubeEmbedUrl(videoUrl);
                if (embedUrl) {
                    frame.src = embedUrl;
                    frame.hidden = false;
                } else {
                    video.src = videoUrl;
                    video.hidden = false;
                    video.load();
                }

                dialog.showModal();
            });
        });

        video.addEventListener('error', () => {
            if (!video.hidden) {
                errorMessage.textContent = 'This demonstration video could not be played.';
                errorMessage.hidden = false;
            }
        });

        closeButton.addEventListener('click', () => dialog.close());
        dialog.addEventListener('close', stopMedia);
        dialog.addEventListener('click', event => {
            if (event.target === dialog) {
                dialog.close();
            }
        });
    });
})();
