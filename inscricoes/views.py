from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from processos.models import ProcessoSeletivo

from .models import Inscricao


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def confirmar(request, slug):
    processo = get_object_or_404(ProcessoSeletivo, slug=slug, publicado=True)
    existente = request.user.inscricoes.filter(processo=processo).first()
    if existente:
        return redirect("inscricoes:comprovante", protocolo=existente.protocolo)

    if not processo.inscricoes_abertas:
        return render(request, "inscricoes/confirmar.html", {"processo": processo}, status=403)

    if request.method == "POST":
        inscricao, _ = Inscricao.objects.get_or_create(candidato=request.user, processo=processo)
        return redirect("inscricoes:comprovante", protocolo=inscricao.protocolo)

    return render(
        request, "inscricoes/confirmar.html", {"processo": processo, "pode_confirmar": True}
    )


@login_required
@never_cache
@require_safe
def comprovante(request, protocolo):
    inscricao = get_object_or_404(
        request.user.inscricoes.select_related("processo"), protocolo=protocolo
    )
    return render(request, "inscricoes/comprovante.html", {"inscricao": inscricao})
