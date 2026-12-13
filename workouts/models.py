
from django.conf import settings
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from exercise_library.models import Exercise
from fittrack.storage import get_video_storage


class WorkoutPlan(models.Model):

    CATEGORY_CHOICES = [
        ('Strength', 'Strength'),
        ('Cardio', 'Cardio'),
        ('Core', 'Core'),
        ('Flexibility', 'Flexibility'),
        ('Full Body', 'Full Body'),
    ]

    DIFFICULTY_CHOICES = [
        ('Beginner', 'Beginner'),
        ('Intermediate', 'Intermediate'),
        ('Advanced', 'Advanced'),
    ]

    STATUS_CHOICES = [
        ('Planned', 'Planned'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('Missed', 'Missed'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='workout_plans'
    )

    title = models.CharField(max_length=150)
    description = models.TextField(blank=True, default="")

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default='Strength'
    )

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='Beginner'
    )

    scheduled_date = models.DateField(default=timezone.localdate)

    duration = models.PositiveIntegerField(
        default=30,
        help_text="Estimated workout duration in minutes."
    )

    video_file = models.FileField(
        upload_to='workout_videos/',
        blank=True,
        storage=get_video_storage,
        validators=[FileExtensionValidator(
            allowed_extensions=['mp4', 'webm', 'm4v', 'ogv', 'ogg']
        )],
        help_text='Optional workout video (MP4, WebM, M4V, OGV, or OGG).',
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Planned'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['scheduled_date', '-created_at']

    def __str__(self):
        return self.title

    @property
    def exercise_count(self):
        return self.exercises.count()


class WorkoutExercise(models.Model):

    workout = models.ForeignKey(
        WorkoutPlan,
        on_delete=models.CASCADE,
        related_name='exercises'
    )

    # Nullable to preserve existing manually created exercises.
    exercise = models.ForeignKey(
        Exercise,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workout_entries'
    )

    exercise_name = models.CharField(max_length=150)

    sets = models.PositiveIntegerField(default=3)
    repetitions = models.PositiveIntegerField(default=12)

    duration = models.PositiveIntegerField(
        default=0,
        help_text="Exercise duration in seconds."
    )

    rest_time = models.PositiveIntegerField(
        default=60,
        help_text="Rest time in seconds."
    )

    notes = models.TextField(blank=True)

    order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']

    def save(self, *args, **kwargs):

        if self.exercise:
            self.exercise_name = self.exercise.name

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.exercise_name} - {self.workout.title}"


class WorkoutSession(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='workout_sessions',
    )
    plan = models.ForeignKey(
        WorkoutPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sessions',
    )
    title = models.CharField(max_length=150)
    category = models.CharField(
        max_length=30,
        choices=WorkoutPlan.CATEGORY_CHOICES,
        default='Strength',
    )
    date = models.DateField(default=timezone.localdate)
    duration_minutes = models.PositiveIntegerField(
        default=30,
        validators=[MinValueValidator(1)],
        help_text='Actual workout duration in minutes.',
    )
    calories_burned = models.PositiveIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f'{self.title} - {self.date}'
