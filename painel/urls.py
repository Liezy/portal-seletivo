from django.urls import path

from . import views

app_name = "painel"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("candidatos/", views.candidatos, name="candidatos"),
    path("candidatos/<int:pk>/", views.detalhe_candidato, name="detalhe_candidato"),
    path("inscricoes/", views.inscricoes, name="inscricoes"),
    path("inscricoes/<uuid:protocolo>/", views.detalhe_inscricao, name="detalhe_inscricao"),
    path("processos/", views.processos, name="processos"),
    path("processos/novo/", views.formulario_processo, name="novo_processo"),
    path("processos/<int:pk>/editar/", views.formulario_processo, name="editar_processo"),
    path("processos/<int:pk>/visibilidade/", views.visibilidade_processo, name="visibilidade_processo"),
    path("processos/<int:pk>/excluir/", views.excluir_processo, name="excluir_processo"),
    path("processos/<int:processo_pk>/publicacoes/", views.publicacoes, name="publicacoes"),
    path(
        "processos/<int:processo_pk>/publicacoes/nova/",
        views.formulario_publicacao,
        name="nova_publicacao",
    ),
    path(
        "processos/<int:processo_pk>/publicacoes/<int:pk>/editar/",
        views.formulario_publicacao,
        name="editar_publicacao",
    ),
    path(
        "processos/<int:processo_pk>/publicacoes/<int:pk>/excluir/",
        views.excluir_publicacao,
        name="excluir_publicacao",
    ),
]
