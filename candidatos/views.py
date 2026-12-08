from urllib.parse import urlsplit

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.urls import Resolver404, resolve, reverse
from django.utils import timezone
from django.utils.functional import cached_property
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from processos.models import ProcessoSeletivo

from .forms import CadastroForm, DadosCandidatoForm, LoginForm
from .models import Usuario


def processo_de_retorno(request, destino):
    if not url_has_allowed_host_and_scheme(
        destino, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return None
    try:
        rota = resolve(urlsplit(destino).path)
    except (Resolver404, ValueError):
        return None
    if rota.view_name in {"processos:detalhe", "inscricoes:confirmar"}:
        return ProcessoSeletivo.objects.filter(publicado=True, slug=rota.kwargs["slug"]).first()
    return None


class EntrarView(LoginView):
    template_name = "candidatos/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    @cached_property
    def processo_retorno(self):
        return processo_de_retorno(self.request, super().get_redirect_url())

    def get_redirect_url(self):
        if self.processo_retorno:
            return reverse("processos:detalhe", args=[self.processo_retorno.slug])
        return ""

    def get_context_data(self, **kwargs):
        return super().get_context_data(processo_retorno=self.processo_retorno, **kwargs)

    def get_success_url(self):
        if self.request.user.is_active and self.request.user.is_staff:
            return reverse("painel:inicio")
        return super().get_success_url()


def cadastro(request):
    processo = processo_de_retorno(request, request.POST.get("next", request.GET.get("next")))
    destino = reverse("processos:detalhe", args=[processo.slug]) if processo else ""
    if request.user.is_authenticated:
        if destino and not request.user.is_staff:
            return redirect(destino)
        return redirect("candidatos:inicio")

    form = CadastroForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            if not Usuario.objects.filter(email=form.cleaned_data["email"]).exists():
                raise
            form.add_error("email", "Já existe uma conta com este e-mail.")
        else:
            messages.success(request, "Conta criada. Entre para acessar a área do candidato.")
            return redirect(reverse("candidatos:login", query={"next": destino} if destino else None))

    return render(
        request, "candidatos/cadastro.html",
        {"form": form, "next": destino, "processo_retorno": processo},
    )


@login_required
def inicio(request):
    hoje = timezone.localdate()
    processos = ProcessoSeletivo.objects.filter(
        publicado=True,
        situacao=ProcessoSeletivo.Situacao.ABERTO,
        inicio_inscricoes__lte=hoje,
        fim_inscricoes__gte=hoje,
    )
    return render(request, "candidatos/inicio.html", {"processos": processos})


@login_required
@never_cache
def inscricoes(request):
    inscricoes = request.user.inscricoes.select_related("processo")
    return render(request, "candidatos/inscricoes.html", {"inscricoes": inscricoes})


@login_required
@require_http_methods(["GET", "POST"])
def dados(request):
    form = DadosCandidatoForm(
        request.POST if request.method == "POST" else None,
        instance=request.user,
    )
    if request.method == "POST" and form.is_valid():
        usuario = form.save(commit=False)
        usuario.save(update_fields=["nome_completo"])
        messages.success(request, "Nome atualizado.")
        return redirect("candidatos:dados")

    return render(request, "candidatos/dados.html", {"form": form})
