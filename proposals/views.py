"""
proposals/views.py
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from core.decorators import company_required, profile_required, promoter_required
from campaigns.models import Campaign
from payments.services import NotificationService
from .forms import ProposalForm, ProposalRejectionForm
from .models import Proposal


@promoter_required
@profile_required
def send_proposal(request, campaign_pk):
    campaign = get_object_or_404(Campaign, pk=campaign_pk, status=Campaign.Status.OPEN)
    promoter = request.user.promoter_profile

    # Check for existing proposal
    if Proposal.objects.filter(campaign=campaign, promoter=promoter).exists():
        messages.warning(request, "Você já enviou uma proposta para esta campanha.")
        return redirect("proposals:sent")

    if request.method == "POST":
        form = ProposalForm(request.POST)
        if form.is_valid():
            try:
                proposal = form.save(commit=False)
                proposal.campaign = campaign
                proposal.promoter = promoter
                proposal.save()
                messages.success(request, "Proposta enviada com sucesso! Aguarde a resposta da empresa.")
                return redirect("proposals:sent")
            except IntegrityError:
                messages.error(request, "Você já enviou uma proposta para esta campanha.")
    else:
        form = ProposalForm(initial={"proposed_value": campaign.budget_per_promoter})
    from plans.services import get_commission_rate
    rate = get_commission_rate(campaign.company)
    return render(request, "proposals/proposal_form.html", {
        "form": form, "campaign": campaign,
        "fee_rate": rate, "fee_percent": int(rate * 100),
    })


@promoter_required
def sent_proposals(request):
    profile = request.user.promoter_profile
    proposals = Proposal.objects.filter(promoter=profile).select_related(
        "campaign", "campaign__company"
    )
    return render(request, "proposals/sent_proposals.html", {"proposals": proposals})


@company_required
@profile_required
def received_proposals(request, campaign_pk=None):
    profile = request.user.company_profile
    if campaign_pk:
        campaign = get_object_or_404(Campaign, pk=campaign_pk, company=profile)
        proposals = Proposal.objects.filter(campaign=campaign).select_related(
            "promoter", "promoter__user"
        )
    else:
        proposals = Proposal.objects.filter(
            campaign__company=profile
        ).select_related("campaign", "promoter", "promoter__user")
        campaign = None
    return render(request, "proposals/received_proposals.html", {
        "proposals": proposals,
        "campaign": campaign,
    })


@company_required
def proposal_detail(request, pk):
    proposal = get_object_or_404(Proposal, pk=pk)
    if proposal.campaign.company.user != request.user:
        raise PermissionDenied
    return render(request, "proposals/proposal_detail.html", {"proposal": proposal})


@company_required
def approve_proposal(request, pk):
    proposal = get_object_or_404(Proposal, pk=pk)
    if proposal.campaign.company.user != request.user:
        raise PermissionDenied
    if proposal.status != Proposal.Status.SENT:
        messages.error(request, "Esta proposta não pode ser aprovada.")
        return redirect("proposals:received")
    proposal.approve()   # signal cria o pagamento retido e notifica
    messages.success(request, f"Proposta de {proposal.promoter.user.full_name} aprovada!")
    return redirect("proposals:received")


@company_required
def reject_proposal(request, pk):
    proposal = get_object_or_404(Proposal, pk=pk)
    if proposal.campaign.company.user != request.user:
        raise PermissionDenied
    if request.method == "POST":
        form = ProposalRejectionForm(request.POST)
        if form.is_valid():
            reason = form.cleaned_data.get("reason", "")
            proposal.reject(reason=reason)
            NotificationService.send(
                recipient=proposal.promoter.user,
                notification_type="proposal_rejected",
                title="Proposta recusada",
                message=f"Sua proposta para '{proposal.campaign.name}' foi recusada. {reason}",
            )
            messages.success(request, "Proposta recusada.")
            return redirect("proposals:received")
    else:
        form = ProposalRejectionForm()
    return render(request, "proposals/reject_proposal.html", {
        "form": form, "proposal": proposal
    })
