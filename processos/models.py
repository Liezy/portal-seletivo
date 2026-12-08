from django.core.validators import URLValidator
from django.db import models
from django.utils import timezone


class ProcessoSeletivo(models.Model):
    class Situacao(models.TextChoices):
        ABERTO = "abertos", "Aberto"
        EM_ANDAMENTO = "em-andamento", "Em andamento"
        ENCERRADO = "encerrados", "Encerrado"

    titulo = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    descricao = models.TextField()
    situacao = models.CharField(max_length=12, choices=Situacao)
    inicio_inscricoes = models.DateField()
    fim_inscricoes = models.DateField()
    publicado = models.BooleanField(default=False)

    class Meta:
        ordering = ["pk"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(fim_inscricoes__gte=models.F("inicio_inscricoes")),
                name="processo_periodo_inscricoes_valido",
            ),
        ]

    def __str__(self):
        return self.titulo

    @property
    def inscricoes_abertas(self):
        return (
            self.publicado
            and self.situacao == self.Situacao.ABERTO
            and self.inicio_inscricoes <= timezone.localdate() <= self.fim_inscricoes
        )


class Publicacao(models.Model):
    processo = models.ForeignKey(
        ProcessoSeletivo, on_delete=models.CASCADE, related_name="publicacoes"
    )
    titulo = models.CharField(max_length=200)
    data_publicacao = models.DateField()
    arquivo = models.FileField(upload_to="publicacoes/", blank=True)
    link_externo = models.URLField(
        max_length=500, blank=True, validators=[URLValidator(schemes=["http", "https"])]
    )

    class Meta:
        ordering = ["-data_publicacao", "-pk"]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(arquivo="") | ~models.Q(link_externo=""),
                name="publicacao_exige_arquivo_ou_link",
                violation_error_message="Informe um arquivo ou link externo.",
            ),
        ]

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.titulo
