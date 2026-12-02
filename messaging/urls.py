from django.urls import path
from . import views

app_name = "messaging"

urlpatterns = [
    path("", views.inbox, name="inbox"),
    path("proposta/<int:proposal_pk>/", views.conversation, name="conversation"),
]
