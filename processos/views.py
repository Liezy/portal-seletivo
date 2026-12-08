from django.db.models import Count
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.cache import never_cache

from .models import ProcessoSeletivo, Publicacao


def lista(request):
    processos = ProcessoSeletivo.objects.filter(publicado=True)
    totais = {
        linha["situacao"]: linha["total"]
        for linha in processos.order_by().values("situacao").annotate(total=Count("pk"))
    }
    total_publicados = sum(totais.values())
    filtro = request.GET.get("situacao", "")
    if filtro in ProcessoSeletivo.Situacao.values:
        processos = processos.filter(situacao=filtro)
    else:
        filtro = ""

    filtros = [
        ("", "Todos os processos", total_publicados),
        (ProcessoSeletivo.Situacao.ABERTO, "Abertos", totais.get(ProcessoSeletivo.Situacao.ABERTO, 0)),
        (ProcessoSeletivo.Situacao.EM_ANDAMENTO, "Em andamento", totais.get(ProcessoSeletivo.Situacao.EM_ANDAMENTO, 0)),
        (ProcessoSeletivo.Situacao.ENCERRADO, "Encerrados", totais.get(ProcessoSeletivo.Situacao.ENCERRADO, 0)),
    ]
    return render(
        request,
        "processos/lista.html",
        {
            "processos": processos,
            "filtros": filtros,
            "filtro_atual": filtro,
            "rotulo_filtro": next(rotulo for valor, rotulo, _ in filtros if valor == filtro),
            "total_resultados": totais.get(filtro, 0) if filtro else total_publicados,
            "hoje": timezone.localdate(),
        },
    )


@never_cache
def detalhe(request, slug):
    processo = get_object_or_404(ProcessoSeletivo, slug=slug, publicado=True)
    inscricao = None
    if request.user.is_authenticated:
        inscricao = request.user.inscricoes.filter(processo=processo).first()
    return render(
        request, "processos/detalhe.html",
        {"processo": processo, "inscricao": inscricao, "hoje": timezone.localdate()},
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
