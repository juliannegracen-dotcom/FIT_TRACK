
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models

from fittrack.storage import get_video_storage


class Exercise(models.Model):

    CATEGORY_CHOICES = [
        ('Chest', 'Chest'),
        ('Back', 'Back'),
        ('Arms', 'Arms'),
        ('Legs', 'Legs'),
        ('Shoulders', 'Shoulders'),
        ('Core', 'Core'),
        ('Cardio', 'Cardio'),
        ('Full Body', 'Full Body'),
    ]

    DIFFICULTY_CHOICES = [
        ('Beginner', 'Beginner'),
        ('Intermediate', 'Intermediate'),
        ('Advanced', 'Advanced'),
    ]

    EQUIPMENT_CHOICES = [
        ('None', 'No Equipment'),
        ('Dumbbell', 'Dumbbell'),
        ('Barbell', 'Barbell'),
        ('Resistance Band', 'Resistance Band'),
        ('Machine', 'Gym Machine'),
        ('Kettlebell', 'Kettlebell'),
        ('Other', 'Other'),
    ]

    name = models.CharField(max_length=150)

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES
    )

    muscle_group = models.CharField(
        max_length=50,
        blank=True
    )

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='Beginner'
    )

    equipment = models.CharField(
        max_length=30,
        choices=EQUIPMENT_CHOICES,
        default='None'
    )

    description = models.TextField(blank=True)
    instructions = models.TextField(blank=True)

    image_url = models.URLField(blank=True)
    video_file = models.FileField(
        upload_to='exercise_videos/',
        blank=True,
        storage=get_video_storage,
        validators=[FileExtensionValidator(
            allowed_extensions=['mp4', 'webm', 'm4v', 'ogv', 'ogg']
        )],
        help_text='Optional downloaded demonstration video (MP4, WebM, M4V, OGV, or OGG).',
    )

    default_sets = models.PositiveIntegerField(default=3)
    default_repetitions = models.PositiveIntegerField(default=12)
    default_duration = models.PositiveIntegerField(default=0)
    default_rest_time = models.PositiveIntegerField(default=60)

    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='custom_exercises'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return self.name


class ExerciseFavorite(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='exercise_favorites'
    )

    exercise = models.ForeignKey(
        Exercise,
        on_delete=models.CASCADE,
        related_name='favorites'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'exercise'],
                name='unique_user_exercise_favorite'
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.exercise.name}"
