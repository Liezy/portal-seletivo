from django.urls import path

from . import views

app_name = "processos"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("processos/<slug:slug>/", views.detalhe, name="detalhe"),
    path(
        "processos/<slug:slug>/publicacoes/<int:pk>/arquivo/",
        views.arquivo_publicacao,
        name="arquivo_publicacao",
    ),
]
