from django.urls import path

from . import api

urlpatterns = [
    path("tasks", api.tasks),
    path("tasks/<str:ma>", api.task_detail),
    path("tasks/<str:ma>/status", api.task_status),
    path("notes", api.notes),
    path("notes/<str:ma>", api.note_detail),
    path("notes/<str:ma>/pin", api.note_pin),
]
