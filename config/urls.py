from django.urls import include, path

urlpatterns = [
    path("candidato/", include("candidatos.urls")),
    path("painel/", include("painel.urls")),
    path("", include("inscricoes.urls")),
    path("", include("processos.urls")),
]
