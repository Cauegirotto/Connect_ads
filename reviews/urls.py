from django.urls import path
from . import views

app_name = "reviews"

urlpatterns = [
    path("proposta/<int:proposal_pk>/avaliar/", views.create_review, name="create"),
]
