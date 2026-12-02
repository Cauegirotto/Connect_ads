from django.urls import path
from . import views

app_name = "deliveries"

urlpatterns = [
    path("minhas/", views.promoter_deliveries, name="promoter_list"),
    path("recebidas/", views.company_deliveries, name="company_list"),
    path("<int:pk>/", views.delivery_detail, name="detail"),
    path("<int:pk>/aprovar/", views.approve_delivery, name="approve"),
    path("<int:pk>/ajustes/", views.request_changes, name="request_changes"),
    path("<int:pk>/recusar/", views.reject_delivery, name="reject"),
    path("proposta/<int:proposal_pk>/enviar/", views.submit_delivery, name="submit"),
]
