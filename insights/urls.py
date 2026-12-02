from django.urls import path
from . import views

app_name = "insights"

urlpatterns = [
    path("enviar/", views.submit_insight, name="submit"),
    path("meus/", views.my_insights, name="my_insights"),
    path("divulgador/<int:promoter_pk>/", views.public_insight, name="public"),
]
