from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.urls import Resolver404, resolve, reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from processos.models import ProcessoSeletivo

from .forms import CadastroForm, DadosCandidatoForm, LoginForm
from .models import Usuario


class EntrarView(LoginView):
    template_name = "candidatos/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        if self.request.user.is_active and self.request.user.is_staff:
            return reverse("painel:inicio")
        destino = self.get_redirect_url()
        if destino:
            try:
                rota = resolve(urlsplit(destino).path)
            except Resolver404:
                pass
            else:
                if rota.view_name == "processos:detalhe":
                    return destino
                if rota.view_name == "inscricoes:confirmar":
                    return reverse("processos:detalhe", kwargs=rota.kwargs)
        return self.get_default_redirect_url()


def cadastro(request):
    if request.user.is_authenticated:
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
            return redirect("candidatos:login")

    return render(request, "candidatos/cadastro.html", {"form": form})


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
from urllib.parse import urlsplit
