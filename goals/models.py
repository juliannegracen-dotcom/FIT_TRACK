from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Goal(models.Model):
    DIRECTION_CHOICES = [
        ('increase', 'Increase'),
        ('decrease', 'Decrease'),
    ]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Completed', 'Completed'),
        ('Paused', 'Paused'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='fitness_goals',
    )
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    baseline_value = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    current_value = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    target_value = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    unit = models.CharField(max_length=20, default='reps')
    direction = models.CharField(
        max_length=10,
        choices=DIRECTION_CHOICES,
        default='increase',
    )
    status = models.CharField(
        max_length=12,
        choices=STATUS_CHOICES,
        default='Active',
    )
    start_date = models.DateField(default=timezone.localdate)
    target_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['status', 'target_date', '-created_at']

    def __str__(self):
        return self.title

    @property
    def progress_percent(self):
        if self.direction == 'decrease':
            span = self.baseline_value - self.target_value
            progress = self.baseline_value - self.current_value
        else:
            span = self.target_value - self.baseline_value
            progress = self.current_value - self.baseline_value

        if span <= 0:
            return 100 if self.current_value == self.target_value else 0

        return max(0, min(100, round(float(progress / span) * 100)))
