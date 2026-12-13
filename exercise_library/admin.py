from django.contrib import admin

from .models import Exercise


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'difficulty', 'equipment', 'has_video')
    list_filter = ('category', 'difficulty', 'equipment', 'is_active')
    search_fields = ('name', 'muscle_group', 'description')
    readonly_fields = ('created_at',)

    @admin.display(boolean=True, description='Video demo')
    def has_video(self, exercise):
        return bool(exercise.video_file)
