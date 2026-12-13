document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('form[data-confirm]').forEach(form => {
        form.addEventListener('submit', event => {
            if (!window.confirm(form.dataset.confirm)) {
                event.preventDefault();
            }
        });
    });

    const weight = document.querySelector('#id_weight_kg');
    const height = document.querySelector('#id_height_cm');
    const bmiPreview = document.querySelector('#bmi-preview');

    const updateBmiPreview = () => {
        if (!weight || !height || !bmiPreview) return;

        const weightValue = Number(weight.value);
        const heightValue = Number(height.value) / 100;

        bmiPreview.textContent = weightValue > 0 && heightValue > 0
            ? `BMI preview: ${(weightValue / (heightValue ** 2)).toFixed(1)}`
            : 'Enter weight and height to preview BMI.';
    };

    weight?.addEventListener('input', updateBmiPreview);
    height?.addEventListener('input', updateBmiPreview);
    updateBmiPreview();
});
