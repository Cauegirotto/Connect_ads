from django.urls import path
from . import views

app_name = "campaigns"

urlpatterns = [
    path("", views.campaign_list, name="list"),
    path("nova/", views.create_campaign, name="create"),
    path("minhas/", views.my_campaigns, name="my_campaigns"),
    path("<int:pk>/", views.campaign_detail, name="detail"),
    path("<int:pk>/editar/", views.edit_campaign, name="edit"),
    path("<int:pk>/publicar/", views.publish_campaign, name="publish"),
    path("<int:pk>/cancelar/", views.cancel_campaign, name="cancel"),
    path("<int:pk>/destacar/", views.feature_campaign, name="feature"),
]
