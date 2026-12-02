"""
promoters/views.py
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from core.decorators import promoter_required
from .forms import PromoterProfileForm
from .models import PromoterProfile


@login_required
def create_profile(request):
    if not request.user.is_promoter:
        messages.error(request, "Apenas divulgadores podem criar este perfil.")
        return redirect("dashboard:home")
    if hasattr(request.user, "promoter_profile"):
        return redirect("promoters:edit_profile")
    if request.method == "POST":
        form = PromoterProfileForm(request.POST, request.FILES)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            form.save_m2m()
            messages.success(request, "Perfil de divulgador criado com sucesso!")
            return redirect("dashboard:home")
    else:
        form = PromoterProfileForm()
    return render(request, "promoters/promoter_profile_form.html", {"form": form, "action": "Criar"})


@promoter_required
def edit_profile(request):
    profile = get_object_or_404(PromoterProfile, user=request.user)
    if request.method == "POST":
        form = PromoterProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Perfil atualizado com sucesso!")
            return redirect("dashboard:home")
    else:
        form = PromoterProfileForm(instance=profile)
    return render(request, "promoters/promoter_profile_form.html", {"form": form, "action": "Editar"})


def public_profile(request, pk):
    profile = get_object_or_404(PromoterProfile, pk=pk, is_active=True)
    return render(request, "promoters/promoter_public_profile.html", {"profile": profile})
