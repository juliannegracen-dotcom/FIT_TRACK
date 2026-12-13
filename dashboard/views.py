
from datetime import timedelta

from django.db.models import Count, Sum
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from goals.models import Goal
from workouts.models import WorkoutPlan, WorkoutSession


@login_required
def dashboard_view(request):
    today = timezone.localdate()
    sessions_today = WorkoutSession.objects.filter(user=request.user, date=today)
    today_totals = sessions_today.aggregate(
        calories=Sum('calories_burned'),
        minutes=Sum('duration_minutes'),
    )

    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    week_sessions = WorkoutSession.objects.filter(
        user=request.user,
        date__range=(week_start, week_end),
    )
    counts_by_date = {
        row['date']: row['count']
        for row in week_sessions.values('date').annotate(count=Count('id'))
    }
    weekly_activity = []
    for offset in range(7):
        activity_date = week_start + timedelta(days=offset)
        count = counts_by_date.get(activity_date, 0)
        weekly_activity.append({
            'label': activity_date.strftime('%a')[0],
            'count': count,
            'height': min(100, round(count / 4 * 100)),
        })

    scheduled_plans = WorkoutPlan.objects.filter(
        user=request.user,
        scheduled_date__range=(week_start, week_end),
    )
    scheduled_dates = set(scheduled_plans.values_list('scheduled_date', flat=True))
    week_days = [{
        'label': (week_start + timedelta(days=offset)).strftime('%a')[0],
        'scheduled': week_start + timedelta(days=offset) in scheduled_dates,
    } for offset in range(7)]

    active_goals = Goal.objects.filter(user=request.user, status='Active')
    goal_progress = round(
        sum(goal.progress_percent for goal in active_goals) / active_goals.count()
    ) if active_goals.exists() else 0

    context = {
        'active_page': 'dashboard',
        'today': today,
        'username': request.user.first_name or request.user.username,
        'calories_burned': today_totals['calories'] or 0,
        'workout_minutes': today_totals['minutes'] or 0,
        'workouts_completed': sessions_today.count(),
        'goal_progress': goal_progress,
        'active_goal': active_goals.first(),
        'today_plans': WorkoutPlan.objects.filter(
            user=request.user,
            scheduled_date=today,
        )[:3],
        'week_days': week_days,
        'weekly_activity': weekly_activity,
        'week_calories_burned': week_sessions.aggregate(total=Sum('calories_burned'))['total'] or 0,
        'week_workout_minutes': week_sessions.aggregate(total=Sum('duration_minutes'))['total'] or 0,
    }

    return render(request, 'dashboard/home.html', context)
