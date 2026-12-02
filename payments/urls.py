from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [
    path("carteira/", views.wallet, name="wallet"),
    path("adicionar-credito/", views.add_credit, name="add_credit"),
    path("saque/", views.withdraw, name="withdraw"),
]
