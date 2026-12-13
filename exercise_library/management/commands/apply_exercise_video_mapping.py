from django.conf import settings
from django.core.management.base import BaseCommand

from exercise_library.models import Exercise


VIDEO_PUBLIC_IDS = {
    'Biceps curl': 'Bicep_Curls_DUMBBELL_FORM_TECHNIQUE',
    'Hammer curl': 'Hammer_Curls_With_Dumbbells_3_Form_Tips_For_BIG_GAINS',
    'Skull crusher': 'How_to_do_the_SKULLCRUSHER___2_Minute_Tutorial',
    'Triceps pushdown': 'How_to_do_the_CABLE_TRICEP_PUSHDOWN___2_Minute_Tutorial',
    'Barbell row': 'How_to_do_the_BENT-OVER_BARBELL_ROW___2_Minute_Tutorial',
    'Deadlift': 'How_to_PROPERLY_Deadlift_for_Growth_5_Easy_Steps',
    'Lat pulldown': 'How_to_do_the_LAT_PULLDOWN___2_Minute_Tutorial',
    'Pull-up': 'The_Perfect_Pull_Up_-_Do_it_right',
    'Seated cable row': 'Seated_Cable_Row_Full_Video_Tutorial_Exercise_Guide',
    'Burpees': 'How_To_Do_Burpees_With_Proper_Form',
    'Incline dumbbell press': 'How_to_do_the_INCLINE_DUMBBELL_BENCH_PRESS___2_Minute_Tutorial',
    'Chest dips': 'How_to_do_the_BODYWEIGHT_DIP___2_Minute_Tutorial',
    'Cable fly': 'Mid-Cable_Chest_Fly___Proper_Technique_Common_Mistakes',
    'Walking lunges': 'Walking_Lunge',
    'Romanian deadlift': 'Romanian_Deadlift___Nuffield_Health',
    'Jump rope': 'JUMP_ROPE_LIKE_A_PRO_IN_2_MINUTES_l_LEARN_HOW_TO_SKIP',
    'Plank': 'How_to_do_the_perfect_PLANK__technique_and_common_mistakes',
    'Leg press': 'HOW_TO__Seated_Leg_Press',
    'Bench press': 'How_to_do_the_BARBELL_BENCH_PRESS___2_Minute_Tutorial',
    'Russian twist': 'How_to_Do_a_Russian_Twist___Ab_Workout',
    'Cable crunch': 'Core_Exercise_-_Bodybuilding.com',
    'Squat': 'Exercise_Tutorial_-_Squat',
    'Calf raise': 'Calf_Raises',
    'Arnold press': 'Dumbbell_Arnold_Press',
    'Push-up': 'How_to_do_a_Push-Up___Proper_Form_Technique___NASM',
    'Lateral raise': 'How_to_do_a_Dumbbell_Lateral_Raise',
    'Hanging leg raise': 'Hanging_leg_raise_tutorial',
    'Overhead press': 'The_Perfect_Overhead_Dumbbell_Press',
    'Cycling': '10_Min_HIIT_Cycle_Bike_Workout',
    'Face pull': 'How_To_Do_Cable_Face_Pulls',
    'Treadmill run': 'Steal_This_SKATER_TECHNIQUE_To_Run_Faster_WITHOUT_PAIN',
}


class Command(BaseCommand):
    help = 'Applies the Cloudinary exercise video mapping to the database.'

    def handle(self, *args, **options):
        updated = 0
        for exercise_name, public_id in VIDEO_PUBLIC_IDS.items():
            updated += Exercise.objects.filter(
                name=exercise_name,
                owner__isnull=True,
            ).update(video_file=public_id)

        self.stdout.write(self.style.SUCCESS(
            f'Applied video paths to {updated} exercises.'
        ))
