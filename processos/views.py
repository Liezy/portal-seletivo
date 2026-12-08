from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.views.decorators.cache import never_cache

from .models import ProcessoSeletivo, Publicacao


def lista(request):
    processos = ProcessoSeletivo.objects.filter(publicado=True)
    filtro = request.GET.get("situacao", "")
    if filtro in ProcessoSeletivo.Situacao.values:
        processos = processos.filter(situacao=filtro)
    else:
        filtro = ""

    filtros = [
        ("", "Todos"),
        (ProcessoSeletivo.Situacao.ABERTO, "Abertos"),
        (ProcessoSeletivo.Situacao.EM_ANDAMENTO, "Em andamento"),
        (ProcessoSeletivo.Situacao.ENCERRADO, "Encerrados"),
    ]
    return render(
        request,
        "processos/lista.html",
        {"processos": processos, "filtros": filtros, "filtro_atual": filtro},
    )


@never_cache
def detalhe(request, slug):
    processo = get_object_or_404(ProcessoSeletivo, slug=slug, publicado=True)
    inscricao = None
    if request.user.is_authenticated:
        inscricao = request.user.inscricoes.filter(processo=processo).first()
    return render(
        request, "processos/detalhe.html", {"processo": processo, "inscricao": inscricao}
    )


def arquivo_publicacao(request, slug, pk):
    publicacao = get_object_or_404(
        Publicacao.objects.exclude(arquivo=""),
        pk=pk,
        processo__slug=slug,
        processo__publicado=True,
    )
    try:
        arquivo = publicacao.arquivo.open("rb")
    except FileNotFoundError as erro:
        raise Http404("Arquivo não encontrado.") from erro
    return FileResponse(arquivo, as_attachment=True)
