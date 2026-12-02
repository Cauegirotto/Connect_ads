"""
companies/views.py
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from core.decorators import company_required
from .forms import CompanyProfileForm
from .models import CompanyProfile


@login_required
def create_profile(request):
    if not request.user.is_company:
        messages.error(request, "Apenas empresas podem criar perfil de empresa.")
        return redirect("dashboard:home")
    if hasattr(request.user, "company_profile"):
        return redirect("companies:edit_profile")
    if request.method == "POST":
        form = CompanyProfileForm(request.POST, request.FILES)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            messages.success(request, "Perfil de empresa criado com sucesso!")
            return redirect("dashboard:home")
    else:
        form = CompanyProfileForm()
    return render(request, "companies/company_profile_form.html", {"form": form, "action": "Criar"})


@company_required
def edit_profile(request):
    profile = get_object_or_404(CompanyProfile, user=request.user)
    if request.method == "POST":
        form = CompanyProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Perfil atualizado com sucesso!")
            return redirect("dashboard:home")
    else:
        form = CompanyProfileForm(instance=profile)
    return render(request, "companies/company_profile_form.html", {"form": form, "action": "Editar"})


def public_profile(request, pk):
    profile = get_object_or_404(CompanyProfile, pk=pk, is_active=True)
    return render(request, "companies/company_public_profile.html", {"profile": profile})
