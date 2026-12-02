from django.urls import path
from . import views

app_name = "plans"

urlpatterns = [
    path("", views.plans_list, name="list"),
    path("assinar/<str:plan_type>/", views.subscribe, name="subscribe"),
]
