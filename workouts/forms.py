
from django import forms

from .models import WorkoutPlan, WorkoutExercise, WorkoutSession
from exercise_library.models import Exercise


class WorkoutPlanForm(forms.ModelForm):

    class Meta:
        model = WorkoutPlan

        fields = [
            'title',
            'description',
            'category',
            'difficulty',
            'scheduled_date',
            'duration',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Monday Strength Training'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe your workout plan...',
                'rows': 3
            }),

            'category': forms.Select(attrs={
                'class': 'form-control'
            }),

            'difficulty': forms.Select(attrs={
                'class': 'form-control'
            }),

            'scheduled_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'placeholder': '30'
            }),
        }

    def clean_duration(self):
        duration = self.cleaned_data['duration']

        if duration < 1:
            raise forms.ValidationError(
                "Workout duration must be at least 1 minute."
            )

        return duration


class WorkoutSessionForm(forms.ModelForm):
    class Meta:
        model = WorkoutSession
        fields = [
            'plan',
            'title',
            'category',
            'date',
            'duration_minutes',
            'calories_burned',
            'notes',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Morning strength session'}),
            'date': forms.DateInput(attrs={'type': 'date'}),
            'duration_minutes': forms.NumberInput(attrs={'min': 1}),
            'calories_burned': forms.NumberInput(attrs={'min': 0}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'How did the workout go?'}),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['plan'].queryset = WorkoutPlan.objects.filter(user=user)
        self.fields['plan'].required = False
        self.fields['plan'].empty_label = 'Standalone workout (no plan)'
        self.fields['title'].required = False

    def clean(self):
        cleaned_data = super().clean()
        plan = cleaned_data.get('plan')

        if plan:
            if not cleaned_data.get('title'):
                cleaned_data['title'] = plan.title
            if not cleaned_data.get('category'):
                cleaned_data['category'] = plan.category
        elif not cleaned_data.get('title'):
            self.add_error('title', 'Enter a name for this workout.')

        return cleaned_data


class WorkoutExerciseForm(forms.ModelForm):

    class Meta:
        model = WorkoutExercise

        fields = [
            'sets',
            'repetitions',
            'duration',
            'rest_time',
            'notes',
        ]

        widgets = {
            'sets': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),

            'repetitions': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),

            'duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),

            'rest_time': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),

            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional exercise notes...'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        sets = cleaned_data.get('sets')
        repetitions = cleaned_data.get('repetitions')
        duration = cleaned_data.get('duration')

        if sets is not None and sets < 1:
            self.add_error('sets', 'At least 1 set is required.')

        if repetitions is not None and repetitions < 0:
            self.add_error('repetitions', 'Repetitions cannot be negative.')

        if duration is not None and duration < 0:
            self.add_error('duration', 'Duration cannot be negative.')

        if repetitions == 0 and duration == 0:
            self.add_error(
                'repetitions',
                'Enter repetitions or an exercise duration.'
            )

        return cleaned_data


class ExerciseForm(forms.ModelForm):

    class Meta:
        model = Exercise

        fields = [
            'name',
            'category',
            'difficulty',
            'equipment',
            'description',
            'instructions',
            'image_url',
            'default_sets',
            'default_repetitions',
            'default_duration',
            'default_rest_time',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Exercise name'
            }),

            'category': forms.Select(attrs={
                'class': 'form-control'
            }),

            'difficulty': forms.Select(attrs={
                'class': 'form-control'
            }),

            'equipment': forms.Select(attrs={
                'class': 'form-control'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),

            'instructions': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Explain how to perform this exercise...'
            }),

            'image_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Optional image URL'
            }),

            'default_sets': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),

            'default_repetitions': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),

            'default_duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),

            'default_rest_time': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        repetitions = cleaned_data.get('default_repetitions')
        duration = cleaned_data.get('default_duration')

        if repetitions == 0 and duration == 0:
            raise forms.ValidationError(
                "Provide default repetitions or a duration."
            )

        return cleaned_data
