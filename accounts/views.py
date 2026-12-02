"""
accounts/views.py
"""
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import LoginForm, RegisterForm
from .models import User


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bem-vindo(a), {user.full_name}! Complete seu perfil para começar.")
            if user.is_company:
                return redirect("companies:create_profile")
            return redirect("promoters:create_profile")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Olá, {user.full_name}! Bem-vindo(a) de volta.")
            next_url = request.GET.get("next", "dashboard:home")
            return redirect(next_url)
    else:
        form = LoginForm()
    return render(request, "accounts/login.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "Você saiu da sua conta.")
    return redirect("accounts:login")


@login_required
def profile_view(request):
    user = request.user
    profile = user.get_profile()
    return render(request, "accounts/profile_detail.html", {
        "profile": profile,
        "user": user,
    })
