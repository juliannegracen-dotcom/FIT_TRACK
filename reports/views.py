import csv
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date

from body_metrics.models import BodyMetric
from workouts.models import WorkoutSession


def _report_period(request):
    today = timezone.localdate()
    raw_start = request.GET.get('start', '')
    raw_end = request.GET.get('end', '')
    start = parse_date(raw_start) if raw_start else today - timedelta(days=29)
    end = parse_date(raw_end) if raw_end else today

    if raw_start and start is None:
        messages.error(request, 'The start date is invalid; using the default start date.')
        start = today - timedelta(days=29)
    if raw_end and end is None:
        messages.error(request, 'The end date is invalid; using today instead.')
        end = today

    if start > end:
        messages.error(request, 'The date range was reversed, so the dates have been swapped.')
        start, end = end, start
    return start, end


@login_required
def report_view(request):
    start, end = _report_period(request)
    workouts = list(WorkoutSession.objects.filter(
        user=request.user,
        date__range=(start, end),
    ).select_related('plan').order_by('date', 'title'))

    if request.GET.get('format') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="fittrack-report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Date', 'Workout', 'Category', 'Duration (minutes)', 'Calories', 'Plan'])
        for workout in workouts:
            writer.writerow([
                workout.date,
                workout.title,
                workout.category,
                workout.duration_minutes,
                workout.calories_burned if workout.calories_burned is not None else '',
                workout.plan.title if workout.plan else '',
            ])
        return response

    category_totals = {}
    for workout in workouts:
        category_totals[workout.category] = category_totals.get(workout.category, 0) + 1

    days = (end - start).days + 1
    metrics = BodyMetric.objects.filter(
        user=request.user,
        date__range=(start, end),
    )
    first_metric = metrics.order_by('date', 'id').first()
    last_metric = metrics.order_by('-date', '-id').first()
    weight_change = None
    if first_metric and last_metric and first_metric.pk != last_metric.pk:
        weight_change = last_metric.weight_kg - first_metric.weight_kg

    max_category_count = max(category_totals.values(), default=0)
    categories = [
        (category, count, round(count / max_category_count * 100))
        for category, count in sorted(
            category_totals.items(),
            key=lambda item: (-item[1], item[0]),
        )
    ]

    return render(request, 'reports/report_view.html', {
        'active_page': 'reports',
        'start': start,
        'end': end,
        'workout_count': len(workouts),
        'workout_minutes': sum(item.duration_minutes for item in workouts),
        'linked_plan_count': sum(1 for item in workouts if item.plan_id),
        'average_per_week': round(len(workouts) * 7 / days, 1),
        'category_totals': categories,
        'weight_change': weight_change,
    })
