from django.urls import path
from . import views

app_name = "notifications"

urlpatterns = [
    path("", views.notification_list, name="list"),
    path("<int:pk>/lida/", views.mark_read, name="mark_read"),
    path("contagem/", views.unread_count, name="unread_count"),
]
