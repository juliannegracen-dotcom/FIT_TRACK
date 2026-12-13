from django.urls import path

from . import views


urlpatterns = [
    path('', views.exercise_list, name='exercise_library'),
    path('<int:pk>/favorite/', views.toggle_favorite, name='exercise_favorite'),
]
