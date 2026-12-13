
from django.contrib import admin
from .models import WorkoutPlan, WorkoutExercise


class WorkoutExerciseInline(admin.TabularInline):
    model = WorkoutExercise
    extra = 1


@admin.register(WorkoutPlan)
class WorkoutPlanAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'user',
        'category',
        'difficulty',
        'scheduled_date',
        'duration',
        'status',
    )

    list_filter = (
        'category',
        'difficulty',
        'status',
        'scheduled_date',
    )

    search_fields = (
        'title',
        'user__username',
    )

    inlines = [WorkoutExerciseInline]


@admin.register(WorkoutExercise)
class WorkoutExerciseAdmin(admin.ModelAdmin):

    list_display = (
        'exercise_name',
        'workout',
        'sets',
        'repetitions',
        'duration',
        'rest_time',
    )

    search_fields = (
        'exercise_name',
        'workout__title',
    )
