from functools import wraps
from string import hexdigits

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.db.models.deletion import ProtectedError, RestrictedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from candidatos.models import Usuario
from inscricoes.models import Inscricao
from processos.models import ProcessoSeletivo, Publicacao

from .forms import AnaliseInscricaoForm, FiltroInscricaoForm, ProcessoSeletivoForm, PublicacaoForm


def acesso_administrativo(view):
    @login_required
    @wraps(view)
    def protegida(request, *args, **kwargs):
        if not (request.user.is_active and request.user.is_staff):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return protegida


def contas_candidatos():
    return Usuario.objects.filter(is_staff=False, is_superuser=False)


@acesso_administrativo
def inicio(request):
    return render(
        request,
        "painel/inicio.html",
        {
            "total_processos": ProcessoSeletivo.objects.count(),
            "total_publicacoes": Publicacao.objects.count(),
            "total_candidatos": contas_candidatos().count(),
            "total_inscricoes": Inscricao.objects.count(),
        },
    )


@acesso_administrativo
def processos(request):
    registros = ProcessoSeletivo.objects.all()
    situacao = request.GET.get("situacao", "")
    if situacao in ProcessoSeletivo.Situacao.values:
        registros = registros.filter(situacao=situacao)
    else:
        situacao = ""

    return render(
        request,
        "painel/processos/lista.html",
        {
            "processos": registros,
            "situacao": situacao,
            "situacoes": ProcessoSeletivo.Situacao.choices,
        },
    )


@acesso_administrativo
@require_http_methods(["GET", "POST"])
def formulario_processo(request, pk=None):
    processo = get_object_or_404(ProcessoSeletivo, pk=pk) if pk is not None else None
    form = ProcessoSeletivoForm(
        request.POST if request.method == "POST" else None,
        instance=processo,
    )
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            duplicados = ProcessoSeletivo.objects.filter(slug=form.cleaned_data["slug"])
            if not duplicados.exclude(pk=pk).exists():
                raise
            form.add_error("slug", "Já existe um processo com este identificador.")
        else:
            mensagem = "Processo cadastrado." if pk is None else "Processo atualizado."
            messages.success(request, mensagem)
            return redirect("painel:processos")

    return render(
        request,
        "painel/processos/formulario.html",
        {"form": form, "editando": pk is not None},
    )


@acesso_administrativo
@require_POST
def visibilidade_processo(request, pk):
    processo = get_object_or_404(ProcessoSeletivo, pk=pk)
    acao = request.POST.get("acao")
    if acao == "publicar":
        processo.publicado = True
        mensagem = "Processo publicado no portal."
    elif acao == "despublicar":
        processo.publicado = False
        mensagem = "Processo retirado do portal público."
    else:
        messages.error(request, "Ação de visibilidade inválida.")
        return redirect("painel:processos")

    processo.save(update_fields=["publicado"])
    messages.success(request, mensagem)
    return redirect("painel:processos")


@acesso_administrativo
@require_http_methods(["GET", "POST"])
def excluir_processo(request, pk):
    processo = get_object_or_404(ProcessoSeletivo, pk=pk)
    if request.method == "POST":
        try:
            processo.delete()
        except (ProtectedError, RestrictedError):
            messages.error(request, "O processo possui registros vinculados que impedem sua exclusão.")
            return redirect("painel:excluir_processo", pk=pk)
        messages.success(request, "Processo excluído.")
        return redirect("painel:processos")

    return render(
        request,
        "painel/processos/excluir.html",
        {"processo": processo, "tem_publicacoes": processo.publicacoes.exists()},
    )


@acesso_administrativo
def publicacoes(request, processo_pk):
    processo = get_object_or_404(ProcessoSeletivo, pk=processo_pk)
    return render(
        request,
        "painel/publicacoes/lista.html",
        {"processo": processo, "publicacoes": processo.publicacoes.all()},
    )


@acesso_administrativo
@require_http_methods(["GET", "POST"])
def formulario_publicacao(request, processo_pk, pk=None):
    processo = get_object_or_404(ProcessoSeletivo, pk=processo_pk)
    publicacao = (
        get_object_or_404(processo.publicacoes, pk=pk)
        if pk is not None
        else Publicacao(processo=processo)
    )
    arquivo_anterior = publicacao.arquivo
    form = PublicacaoForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
        instance=publicacao,
    )
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            publicacao = form.save()
            if arquivo_anterior and arquivo_anterior.name != publicacao.arquivo.name:
                transaction.on_commit(lambda: remover_arquivo_sem_vinculo(arquivo_anterior))
        mensagem = "Publicação cadastrada." if pk is None else "Publicação atualizada."
        messages.success(request, mensagem)
        return redirect("painel:publicacoes", processo_pk=processo.pk)

    return render(
        request,
        "painel/publicacoes/formulario.html",
        {"processo": processo, "form": form, "editando": pk is not None},
    )


@acesso_administrativo
@require_http_methods(["GET", "POST"])
def excluir_publicacao(request, processo_pk, pk):
    publicacao = get_object_or_404(Publicacao, pk=pk, processo_id=processo_pk)
    if request.method == "POST":
        arquivo = publicacao.arquivo
        with transaction.atomic():
            publicacao.delete()
            if arquivo:
                transaction.on_commit(lambda: remover_arquivo_sem_vinculo(arquivo))
        messages.success(request, "Publicação excluída.")
        return redirect("painel:publicacoes", processo_pk=processo_pk)

    return render(request, "painel/publicacoes/excluir.html", {"publicacao": publicacao})


def remover_arquivo_sem_vinculo(arquivo):
    if not Publicacao.objects.filter(arquivo=arquivo.name).exists():
        arquivo.storage.delete(arquivo.name)


@acesso_administrativo
@never_cache
def inscricoes(request):
    registros = Inscricao.objects.select_related("candidato", "processo")
    filtro = FiltroInscricaoForm(request.GET or None)
    if filtro.is_bound:
        filtro.is_valid()
        dados = filtro.cleaned_data
        if processo := dados.get("processo"):
            registros = registros.filter(processo=processo)
        if situacao := dados.get("situacao"):
            registros = registros.filter(situacao=situacao)
        if busca := dados.get("busca"):
            consulta = Q(candidato__nome_completo__icontains=busca) | Q(candidato__email__icontains=busca)
            protocolo = busca.replace("-", "")
            if protocolo and all(caractere in hexdigits for caractere in protocolo):
                consulta |= Q(protocolo__icontains=protocolo)
            registros = registros.filter(consulta)

    return render(
        request, "painel/inscricoes/lista.html", {"inscricoes": registros, "filtro": filtro}
    )


@acesso_administrativo
@never_cache
@require_http_methods(["GET", "POST"])
def detalhe_inscricao(request, protocolo):
    inscricao = get_object_or_404(
        Inscricao.objects.select_related("candidato", "processo"), protocolo=protocolo
    )
    form = AnaliseInscricaoForm(
        request.POST if request.method == "POST" else None,
        instance=inscricao,
    )
    if request.method == "POST" and form.is_valid():
        inscricao = form.save(commit=False)
        inscricao.save(update_fields=["situacao", "observacao_administrativa"])
        messages.success(request, "Inscrição atualizada.")
        return redirect("painel:detalhe_inscricao", protocolo=protocolo)

    return render(
        request, "painel/inscricoes/detalhe.html", {"inscricao": inscricao, "form": form}
    )


@acesso_administrativo
@never_cache
@require_safe
def candidatos(request):
    busca = request.GET.get("busca", "").strip()
    registros = contas_candidatos()
    if busca:
        registros = registros.filter(Q(nome_completo__icontains=busca) | Q(email__icontains=busca))
    registros = registros.annotate(total_inscricoes=Count("inscricoes")).order_by("nome_completo", "pk")
    return render(
        request, "painel/candidatos/lista.html", {"candidatos": registros, "busca": busca}
    )


@acesso_administrativo
@never_cache
@require_safe
def detalhe_candidato(request, pk):
    candidato = get_object_or_404(contas_candidatos(), pk=pk)
    return render(
        request,
        "painel/candidatos/detalhe.html",
        {"candidato": candidato, "inscricoes": candidato.inscricoes.select_related("processo")},
    )
