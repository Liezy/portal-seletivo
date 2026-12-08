from pathlib import Path

from django import forms
from django.core.files.uploadedfile import UploadedFile

from inscricoes.models import Inscricao
from processos.models import ProcessoSeletivo, Publicacao


class ProcessoSeletivoForm(forms.ModelForm):
    class Meta:
        model = ProcessoSeletivo
        fields = (
            "titulo", "slug", "descricao", "situacao",
            "inicio_inscricoes", "fim_inscricoes", "publicado",
        )
        labels = {
            "titulo": "Título",
            "slug": "Identificador na URL",
            "descricao": "Descrição",
            "situacao": "Situação",
            "inicio_inscricoes": "Início das inscrições",
            "fim_inscricoes": "Fim das inscrições",
            "publicado": "Visível no portal público",
        }
        help_texts = {
            "slug": "Use letras sem acento, números, hífens ou sublinhados.",
        }
        widgets = {
            "titulo": forms.TextInput(attrs={"class": "input w-full"}),
            "slug": forms.TextInput(attrs={"class": "input w-full"}),
            "descricao": forms.Textarea(attrs={"class": "textarea w-full", "rows": 5}),
            "situacao": forms.Select(attrs={"class": "select w-full"}),
            "inicio_inscricoes": forms.DateInput(
                format="%Y-%m-%d", attrs={"type": "date", "class": "input w-full"}
            ),
            "fim_inscricoes": forms.DateInput(
                format="%Y-%m-%d", attrs={"type": "date", "class": "input w-full"}
            ),
            "publicado": forms.CheckboxInput(attrs={"class": "checkbox checkbox-sm"}),
        }

    def clean(self):
        dados = super().clean()
        inicio = dados.get("inicio_inscricoes")
        fim = dados.get("fim_inscricoes")
        if inicio and fim and fim < inicio:
            self.add_error("fim_inscricoes", "Informe uma data igual ou posterior ao início das inscrições.")
        return dados


class ArquivoPublicacaoInput(forms.ClearableFileInput):
    template_name = "painel/publicacoes/arquivo.html"


class PublicacaoForm(forms.ModelForm):
    class Meta:
        model = Publicacao
        fields = ("titulo", "data_publicacao", "arquivo", "link_externo")
        labels = {"titulo": "Título", "data_publicacao": "Data de publicação"}
        help_texts = {
            "arquivo": "PDF ou TXT em UTF-8, até 10 MB. Se houver arquivo e link, o portal exibirá o arquivo.",
            "link_externo": "Informe um endereço HTTP ou HTTPS.",
        }
        widgets = {
            "titulo": forms.TextInput(attrs={"class": "input w-full"}),
            "data_publicacao": forms.DateInput(
                format="%Y-%m-%d", attrs={"type": "date", "class": "input w-full"}
            ),
            "arquivo": ArquivoPublicacaoInput(
                attrs={"class": "file-input w-full", "accept": ".pdf,.txt"}
            ),
            "link_externo": forms.URLInput(attrs={"class": "input w-full", "placeholder": "https://"}),
        }

    def clean_arquivo(self):
        arquivo = self.cleaned_data["arquivo"]
        if not isinstance(arquivo, UploadedFile):
            return arquivo

        if arquivo.size > 10 * 1024 * 1024:
            raise forms.ValidationError("O arquivo deve ter até 10 MB.")

        extensao = Path(arquivo.name).suffix.lower()
        try:
            if extensao == ".pdf":
                if not arquivo.read(8).startswith(b"%PDF-"):
                    raise forms.ValidationError("O arquivo não tem um cabeçalho PDF válido.")
            elif extensao == ".txt":
                conteudo = arquivo.read()
                try:
                    conteudo.decode("utf-8-sig")
                except UnicodeDecodeError as erro:
                    raise forms.ValidationError("O arquivo TXT precisa estar em UTF-8.") from erro
                if b"\x00" in conteudo:
                    raise forms.ValidationError("O arquivo TXT contém dados binários.")
            else:
                raise forms.ValidationError("Envie um arquivo PDF ou TXT.")
        finally:
            arquivo.seek(0)
        return arquivo


class FiltroInscricaoForm(forms.Form):
    busca = forms.CharField(
        required=False,
        max_length=254,
        label="Nome, e-mail ou protocolo",
        widget=forms.TextInput(attrs={"class": "input w-full", "type": "search"}),
    )
    processo = forms.ModelChoiceField(
        queryset=ProcessoSeletivo.objects.all(),
        required=False,
        empty_label="Todos os processos",
        label="Processo seletivo",
        widget=forms.Select(attrs={"class": "select w-full"}),
    )
    situacao = forms.ChoiceField(
        required=False,
        choices=[("", "Todas as situações"), *Inscricao.Situacao.choices],
        label="Situação",
        widget=forms.Select(attrs={"class": "select w-full"}),
    )


class AnaliseInscricaoForm(forms.ModelForm):
    class Meta:
        model = Inscricao
        fields = ("situacao", "observacao_administrativa")
        labels = {
            "situacao": "Situação",
            "observacao_administrativa": "Observação ao candidato",
        }
        help_texts = {
            "observacao_administrativa": "Esta mensagem aparece no comprovante. Informe a justificativa em caso de indeferimento.",
        }
        widgets = {
            "situacao": forms.Select(attrs={"class": "select w-full"}),
            "observacao_administrativa": forms.Textarea(attrs={"class": "textarea w-full", "rows": 5}),
        }

    def clean(self):
        dados = super().clean()
        if dados.get("situacao") == Inscricao.Situacao.INDEFERIDA and not dados.get("observacao_administrativa"):
            self.add_error("observacao_administrativa", "Informe a justificativa do indeferimento.")
        return dados
