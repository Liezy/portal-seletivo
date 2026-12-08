from django.urls import path

from . import views

app_name = "inscricoes"

urlpatterns = [
    path("processos/<slug:slug>/inscricao/", views.confirmar, name="confirmar"),
    path("candidato/inscricoes/<uuid:protocolo>/", views.comprovante, name="comprovante"),
]
