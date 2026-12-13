from django.db import migrations


EXERCISE_DETAILS = {
    'Biceps curl': ('Arms', 'Beginner', 'Dumbbell'),
    'Hammer curl': ('Arms', 'Beginner', 'Dumbbell'),
    'Skull crusher': ('Arms', 'Beginner', 'Barbell'),
    'Triceps pushdown': ('Arms', 'Beginner', 'Machine'),
    'Barbell row': ('Back', 'Beginner', 'Barbell'),
    'Deadlift': ('Back', 'Beginner', 'Barbell'),
    'Lat pulldown': ('Back', 'Beginner', 'Machine'),
    'Pull-up': ('Back', 'Beginner', 'Other'),
    'Seated cable row': ('Back', 'Beginner', 'Machine'),
    'Burpees': ('Cardio', 'Beginner', 'None'),
    'Cycling': ('Cardio', 'Beginner', 'Machine'),
    'Jump rope': ('Cardio', 'Beginner', 'Other'),
    'Rowing machine': ('Cardio', 'Beginner', 'Machine'),
    'Treadmill run': ('Cardio', 'Beginner', 'Machine'),
    'Bench press': ('Chest', 'Beginner', 'Barbell'),
    'Cable fly': ('Chest', 'Beginner', 'Machine'),
    'Chest dips': ('Chest', 'Beginner', 'Other'),
    'Incline dumbbell press': ('Chest', 'Beginner', 'Dumbbell'),
    'Push-up': ('Chest', 'Beginner', 'None'),
    'Cable crunch': ('Core', 'Beginner', 'Machine'),
    'Hanging leg raise': ('Core', 'Beginner', 'Other'),
    'Plank': ('Core', 'Beginner', 'None'),
    'Russian twist': ('Core', 'Beginner', 'None'),
    'Calf raise': ('Legs', 'Beginner', 'None'),
    'Leg press': ('Legs', 'Beginner', 'Machine'),
    'Romanian deadlift': ('Legs', 'Beginner', 'Barbell'),
    'Squat': ('Legs', 'Beginner', 'None'),
    'Walking lunges': ('Legs', 'Beginner', 'None'),
    'Arnold press': ('Shoulders', 'Beginner', 'Dumbbell'),
    'Face pull': ('Shoulders', 'Beginner', 'Machine'),
    'Lateral raise': ('Shoulders', 'Beginner', 'Dumbbell'),
    'Overhead press': ('Shoulders', 'Beginner', 'Dumbbell'),
}


def sync_exercise_details(apps, schema_editor):
    Exercise = apps.get_model('exercise_library', 'Exercise')
    for name, (category, difficulty, equipment) in EXERCISE_DETAILS.items():
        Exercise.objects.filter(name=name, owner__isnull=True).update(
            category=category,
            muscle_group=category,
            difficulty=difficulty,
            equipment=equipment,
        )


class Migration(migrations.Migration):
    dependencies = [
        ('exercise_library', '0005_alter_exercise_video_file'),
    ]

    operations = [
        migrations.RunPython(
            sync_exercise_details,
            migrations.RunPython.noop,
        ),
    ]
