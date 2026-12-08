from django import forms
from django.contrib.auth.forms import AuthenticationForm, BaseUserCreationForm

from .models import Usuario


class CadastroForm(BaseUserCreationForm):
    class Meta:
        model = Usuario
        fields = ("nome_completo", "email")
        widgets = {
            "nome_completo": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }

    def clean_email(self):
        return self.cleaned_data["email"].lower()


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label="E-mail",
        widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "username"}),
    )


class DadosCandidatoForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ("nome_completo",)
        labels = {"nome_completo": "Nome completo"}
        widgets = {
            "nome_completo": forms.TextInput(attrs={"class": "input w-full", "autocomplete": "name"}),
        }
