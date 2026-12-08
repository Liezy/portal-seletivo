from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "candidatos"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("inscricoes/", views.inscricoes, name="inscricoes"),
    path("dados/", views.dados, name="dados"),
    path("cadastro/", views.cadastro, name="cadastro"),
    path("login/", views.EntrarView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
]
