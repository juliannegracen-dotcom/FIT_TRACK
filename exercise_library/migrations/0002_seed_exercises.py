from django.db import migrations


EXERCISES = [
    ('Bench press', 'Chest'),
    ('Incline dumbbell press', 'Chest'),
    ('Push-up', 'Chest'),
    ('Cable fly', 'Chest'),
    ('Chest dips', 'Chest'),
    ('Deadlift', 'Back'),
    ('Barbell row', 'Back'),
    ('Pull-up', 'Back'),
    ('Lat pulldown', 'Back'),
    ('Seated cable row', 'Back'),
    ('Squat', 'Legs'),
    ('Romanian deadlift', 'Legs'),
    ('Leg press', 'Legs'),
    ('Walking lunges', 'Legs'),
    ('Calf raise', 'Legs'),
    ('Overhead press', 'Shoulders'),
    ('Lateral raise', 'Shoulders'),
    ('Face pull', 'Shoulders'),
    ('Arnold press', 'Shoulders'),
    ('Biceps curl', 'Arms'),
    ('Hammer curl', 'Arms'),
    ('Triceps pushdown', 'Arms'),
    ('Skull crusher', 'Arms'),
    ('Plank', 'Core'),
    ('Hanging leg raise', 'Core'),
    ('Russian twist', 'Core'),
    ('Cable crunch', 'Core'),
    ('Treadmill run', 'Cardio'),
    ('Rowing machine', 'Cardio'),
    ('Jump rope', 'Cardio'),
    ('Cycling', 'Cardio'),
    ('Burpees', 'Cardio'),
]


def seed_exercises(apps, schema_editor):
    Exercise = apps.get_model('exercise_library', 'Exercise')

    for name, category in EXERCISES:
        Exercise.objects.get_or_create(
            name=name,
            owner=None,
            defaults={
                'category': category,
                'muscle_group': category,
                'difficulty': 'Beginner',
                'equipment': 'None',
                'is_active': True,
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ('exercise_library', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_exercises, migrations.RunPython.noop),
    ]
