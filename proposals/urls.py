from django.urls import path
from . import views

app_name = "proposals"

urlpatterns = [
    path("enviadas/", views.sent_proposals, name="sent"),
    path("recebidas/", views.received_proposals, name="received"),
    path("recebidas/<int:campaign_pk>/", views.received_proposals, name="received_by_campaign"),
    path("<int:pk>/", views.proposal_detail, name="detail"),
    path("<int:pk>/aprovar/", views.approve_proposal, name="approve"),
    path("<int:pk>/recusar/", views.reject_proposal, name="reject"),
    path("campanha/<int:campaign_pk>/enviar/", views.send_proposal, name="send"),
]
