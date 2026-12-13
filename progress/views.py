from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from body_metrics.models import BodyMetric
from goals.models import Goal
from workouts.models import WorkoutSession


@login_required
def progress_overview(request):
    today = timezone.localdate()
    first_week = today - timedelta(days=today.weekday() + 35)
    completed = WorkoutSession.objects.filter(
        user=request.user,
        date__gte=first_week,
        date__lte=today,
    )

    weekly_counts = [0] * 6
    for workout_date in completed.values_list('date', flat=True):
        week_index = (workout_date - first_week).days // 7
        if 0 <= week_index < len(weekly_counts):
            weekly_counts[week_index] += 1

    max_count = max(weekly_counts, default=0)
    weekly_activity = []
    for index, count in enumerate(weekly_counts):
        week_start = first_week + timedelta(days=index * 7)
        weekly_activity.append({
            'label': week_start.strftime('%b %d'),
            'count': count,
            'height': round(count / max_count * 100) if max_count else 0,
        })

    metrics = BodyMetric.objects.filter(user=request.user)
    latest_metric = metrics.first()
    previous_metric = metrics[1] if metrics.count() > 1 else None
    weight_change = None
    if latest_metric and previous_metric:
        weight_change = latest_metric.weight_kg - previous_metric.weight_kg
    completed_count = WorkoutSession.objects.filter(user=request.user).count()

    return render(request, 'progress/progress_overview.html', {
        'active_page': 'progress',
        'completed_count': completed_count,
        'weekly_activity': weekly_activity,
        'latest_metric': latest_metric,
        'previous_metric': previous_metric,
        'weight_change': weight_change,
        'active_goals': Goal.objects.filter(user=request.user, status='Active')[:4],
    })
