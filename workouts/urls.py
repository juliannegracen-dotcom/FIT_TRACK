
from django.urls import path
from . import views

urlpatterns = [

    # Workout Plans
    path(
        '',
        views.workout_list,
        name='workout_list'
    ),

    path(
        'create/',
        views.workout_create,
        name='workout_create'
    ),

    path(
        'history/',
        views.workout_history_redirect,
        name='workout_history'
    ),

    path(
        'log/',
        views.workout_session_create,
        name='workout_session_create'
    ),

    path(
        '<int:pk>/',
        views.workout_detail,
        name='workout_detail'
    ),

    path(
        '<int:pk>/edit/',
        views.workout_edit,
        name='workout_edit'
    ),

    path(
        '<int:pk>/delete/',
        views.workout_delete,
        name='workout_delete'
    ),

    # Exercise Library and Selection
    path(
        '<int:pk>/add-exercise/',
        views.exercise_add,
        name='exercise_add'
    ),

    path(
        'custom-exercise/create/',
        views.exercise_custom_create,
        name='exercise_custom_create'
    ),

    path(
        'exercise/<int:pk>/favorite/',
        views.exercise_toggle_favorite,
        name='exercise_toggle_favorite'
    ),

    # Exercises inside a Workout Plan
    path(
        'exercise/<int:pk>/edit/',
        views.exercise_edit,
        name='exercise_edit'
    ),

    path(
        'exercise/<int:pk>/delete/',
        views.exercise_delete,
        name='exercise_delete'
    ),

    # Workout Status
    path(
        '<int:pk>/update-status/',
        views.workout_update_status,
        name='workout_update_status'
    ),

]
