from base64 import b64encode
from secrets import compare_digest

from django.conf import settings
from django.http import HttpResponse


class AcessoHomologacao:
    def __init__(self, get_response):
        self.get_response = get_response
        credenciais = f"{settings.HOMOLOGACAO_USUARIO}:{settings.HOMOLOGACAO_SENHA}"
        self.token = b64encode(credenciais.encode("utf-8"))

    def __call__(self, request):
        esquema, _, token = request.headers.get("Authorization", "").partition(" ")
        if esquema.lower() == "basic" and compare_digest(token.encode("utf-8"), self.token):
            return self.get_response(request)
        return HttpResponse(
            "Acesso restrito à homologação.",
            status=401,
            headers={"WWW-Authenticate": 'Basic realm="Homologacao", charset="UTF-8"'},
        )
