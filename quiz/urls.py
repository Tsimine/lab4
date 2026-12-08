from django.urls import path

from . import views

app_name = "quiz"

urlpatterns = [
    path("", views.subject_list, name="subject_list"),
    path("subject/<int:subject_id>/", views.take_quiz, name="take_quiz"),
    path("attempt/<int:attempt_id>/", views.result, name="result"),
    path("health/", views.health, name="health"),
]
