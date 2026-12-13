from django import forms

from .models import Goal


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = [
            'title',
            'description',
            'baseline_value',
            'current_value',
            'target_value',
            'unit',
            'direction',
            'start_date',
            'target_date',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Run 5 km'}),
            'description': forms.Textarea(attrs={'rows': 2}),
            'baseline_value': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'current_value': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'target_value': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'unit': forms.TextInput(attrs={'placeholder': 'km, kg, reps...'}),
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'target_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        baseline = cleaned_data.get('baseline_value')
        target = cleaned_data.get('target_value')
        direction = cleaned_data.get('direction')
        start = cleaned_data.get('start_date')
        due = cleaned_data.get('target_date')

        if baseline is not None and target is not None:
            if direction == 'increase' and target <= baseline:
                self.add_error('target_value', 'Target must be above the starting value.')
            elif direction == 'decrease' and target >= baseline:
                self.add_error('target_value', 'Target must be below the starting value.')

        if start and due and due < start:
            self.add_error('target_date', 'Target date must be on or after the start date.')

        return cleaned_data


class GoalProgressForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['current_value', 'status']
        widgets = {
            'current_value': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
        }
