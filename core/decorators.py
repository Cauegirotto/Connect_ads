"""
core/decorators.py — Decorators de permissão para toda a plataforma.
"""
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages


def company_required(view_func):
    """Exige que o usuário logado seja uma empresa."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_company:
            messages.error(request, "Área exclusiva para empresas.")
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


def promoter_required(view_func):
    """Exige que o usuário logado seja um divulgador."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_promoter:
            messages.error(request, "Área exclusiva para divulgadores.")
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """Exige que o usuário logado seja admin."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_admin_user:
            messages.error(request, "Área exclusiva para administradores.")
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


def profile_required(view_func):
    """Redireciona para criação de perfil se o usuário não tiver um."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        user = request.user
        if user.is_company and not hasattr(user, 'company_profile'):
            messages.warning(request, "Complete seu perfil de empresa primeiro.")
            return redirect('companies:create_profile')
        if user.is_promoter and not hasattr(user, 'promoter_profile'):
            messages.warning(request, "Complete seu perfil de divulgador primeiro.")
            return redirect('promoters:create_profile')
        return view_func(request, *args, **kwargs)
    return wrapper


def campaign_owner_required(view_func):
    """Exige que o usuário seja dono da campanha (pelo pk na URL)."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        from campaigns.models import Campaign
        pk = kwargs.get('pk')
        campaign = get_object_or_404(Campaign, pk=pk)
        if not request.user.is_company:
            raise PermissionDenied
        if campaign.company.user != request.user:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


def proposal_owner_required(view_func):
    """Exige que o usuário seja o dono da proposta."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        from proposals.models import Proposal
        pk = kwargs.get('pk')
        proposal = get_object_or_404(Proposal, pk=pk)
        if not request.user.is_promoter:
            raise PermissionDenied
        if proposal.promoter.user != request.user:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper
