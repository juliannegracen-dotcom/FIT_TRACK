from django import forms

from .models import BodyMetric


class BodyMetricForm(forms.ModelForm):
    class Meta:
        model = BodyMetric
        fields = [
            'date',
            'weight_kg',
            'height_cm',
            'body_fat_percent',
            'waist_cm',
            'hip_cm',
            'notes',
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'weight_kg': forms.NumberInput(attrs={'step': '0.1', 'min': '1'}),
            'height_cm': forms.NumberInput(attrs={'step': '0.1', 'min': '50'}),
            'body_fat_percent': forms.NumberInput(attrs={'step': '0.1', 'min': '0', 'max': '100'}),
            'waist_cm': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
            'hip_cm': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Optional notes'}),
        }
