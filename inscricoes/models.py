from uuid import uuid4

from django.conf import settings
from django.db import models


class Inscricao(models.Model):
    class Situacao(models.TextChoices):
        ENVIADA = "enviada", "Enviada"
        HOMOLOGADA = "homologada", "Homologada"
        INDEFERIDA = "indeferida", "Indeferida"

    candidato = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="inscricoes"
    )
    processo = models.ForeignKey(
        "processos.ProcessoSeletivo", on_delete=models.PROTECT, related_name="inscricoes"
    )
    protocolo = models.UUIDField(default=uuid4, unique=True, editable=False)
    data_inscricao = models.DateTimeField(auto_now_add=True)
    situacao = models.CharField(max_length=10, choices=Situacao, default=Situacao.ENVIADA)
    observacao_administrativa = models.TextField(blank=True)

    class Meta:
        ordering = ["-data_inscricao", "-pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["candidato", "processo"], name="inscricao_unica_por_candidato_processo"
            ),
        ]

    def __str__(self):
        return str(self.protocolo)
