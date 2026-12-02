"""
deliveries/views.py
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from core.decorators import company_required, promoter_required
from payments.services import NotificationService, PaymentService
from proposals.models import Proposal
from .forms import DeliveryForm, DeliveryFeedbackForm
from .models import Delivery


@promoter_required
def submit_delivery(request, proposal_pk):
    proposal = get_object_or_404(Proposal, pk=proposal_pk, status=Proposal.Status.APPROVED)
    if proposal.promoter.user != request.user:
        raise PermissionDenied
    if not proposal.can_submit_delivery:
        messages.info(request, "Essa proposta já tem uma entrega em análise ou aprovada.")
        return redirect("deliveries:promoter_list")

    if request.method == "POST":
        form = DeliveryForm(request.POST, request.FILES)
        if form.is_valid():
            delivery = form.save(commit=False)
            delivery.proposal = proposal
            delivery.status = Delivery.Status.SUBMITTED
            delivery.save()
            messages.success(request, "Entrega enviada! Aguarde a revisão da empresa.")
            return redirect("deliveries:promoter_list")
    else:
        form = DeliveryForm()
    return render(request, "deliveries/delivery_form.html", {
        "form": form, "proposal": proposal
    })


@promoter_required
def promoter_deliveries(request):
    profile = request.user.promoter_profile
    deliveries = Delivery.objects.filter(
        proposal__promoter=profile
    ).select_related("proposal__campaign", "proposal__campaign__company")
    return render(request, "deliveries/promoter_deliveries.html", {"deliveries": deliveries})


@company_required
def company_deliveries(request):
    profile = request.user.company_profile
    deliveries = Delivery.objects.filter(
        proposal__campaign__company=profile
    ).select_related("proposal__promoter__user", "proposal__campaign")
    return render(request, "deliveries/company_deliveries.html", {"deliveries": deliveries})


@login_required
def delivery_detail(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    user = request.user
    # Only the promoter owner or the campaign company may view
    is_owner = user.is_promoter and delivery.proposal.promoter.user == user
    is_company = user.is_company and delivery.proposal.campaign.company.user == user
    if not (is_owner or is_company or user.is_admin_user):
        raise PermissionDenied
    return render(request, "deliveries/delivery_detail.html", {
        "delivery": delivery,
        "is_company": is_company,
        "feedback_form": DeliveryFeedbackForm(),
    })


@company_required
def approve_delivery(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    if delivery.proposal.campaign.company.user != request.user:
        raise PermissionDenied
    if delivery.status not in [Delivery.Status.SUBMITTED, Delivery.Status.UNDER_REVIEW]:
        messages.error(request, "Esta entrega não pode ser aprovada no momento.")
        return redirect("deliveries:company_list")

    delivery.approve()   # signal libera o pagamento, notifica e atualiza reputação

    messages.success(request, "Entrega aprovada e pagamento liberado!")
    return redirect("deliveries:company_list")


@company_required
def request_changes(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    if delivery.proposal.campaign.company.user != request.user:
        raise PermissionDenied
    if request.method == "POST":
        form = DeliveryFeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.cleaned_data.get("feedback", "")
            delivery.request_changes(feedback)
            NotificationService.send(
                recipient=delivery.proposal.promoter.user,
                notification_type="delivery_changes",
                title="Ajustes solicitados na entrega",
                message=f"A empresa solicitou ajustes: {feedback}",
                url=f"/entregas/{delivery.pk}/",
            )
            messages.warning(request, "Ajustes solicitados ao divulgador.")
            return redirect("deliveries:company_list")
    return redirect("deliveries:detail", pk=pk)


@company_required
def reject_delivery(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    if delivery.proposal.campaign.company.user != request.user:
        raise PermissionDenied
    delivery.status = Delivery.Status.REJECTED
    delivery.save(update_fields=["status"])   # signal estorna o valor para a empresa
    NotificationService.send(
        recipient=delivery.proposal.promoter.user,
        notification_type="delivery_changes",
        title="Entrega recusada",
        message=f"Sua entrega '{delivery.title}' foi recusada pela empresa.",
        url=f"/entregas/{delivery.pk}/",
    )
    messages.error(request, "Entrega recusada.")
    return redirect("deliveries:company_list")
