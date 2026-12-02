"""
accounts/forms.py
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import User

_BS = "form-control"
_BSS = "form-select"


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": _BS, "placeholder": "seu@email.com"})
    )
    full_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={"class": _BS, "placeholder": "Nome completo"}),
        label="Nome completo",
    )
    role = forms.ChoiceField(
        choices=[("company", "Empresa"), ("promoter", "Divulgador")],
        widget=forms.Select(attrs={"class": _BSS}),
        label="Tipo de conta",
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": _BS, "placeholder": "Senha"}),
        label="Senha",
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": _BS, "placeholder": "Confirme a senha"}),
        label="Confirme a senha",
    )

    class Meta:
        model = User
        fields = ("email", "full_name", "role", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Este e-mail já está em uso.")
        return email


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": _BS, "placeholder": "seu@email.com", "autofocus": True}),
        label="E-mail",
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": _BS, "placeholder": "Senha"}),
        label="Senha",
    )
