from django.urls import path
from . import views

app_name = "promoters"

urlpatterns = [
    path("criar-perfil/", views.create_profile, name="create_profile"),
    path("editar-perfil/", views.edit_profile, name="edit_profile"),
    path("<int:pk>/", views.public_profile, name="public_profile"),
]
