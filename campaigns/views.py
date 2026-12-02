"""
campaigns/views.py
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from core.decorators import campaign_owner_required, company_required, profile_required
from .forms import CampaignForm
from .models import Campaign, CampaignCategory


def campaign_list(request):
    campaigns = Campaign.objects.filter(status=Campaign.Status.OPEN).select_related(
        "company", "category"
    )
    # Filters
    category_id = request.GET.get("category")
    promoter_type = request.GET.get("promoter_type")
    q = request.GET.get("q")

    if category_id:
        campaigns = campaigns.filter(category_id=category_id)
    if promoter_type:
        campaigns = campaigns.filter(
            Q(promoter_type=promoter_type) | Q(promoter_type=Campaign.PromoterType.ANY)
        )
    if q:
        campaigns = campaigns.filter(
            Q(name__icontains=q) | Q(product_service__icontains=q) | Q(description__icontains=q)
        )

    categories = CampaignCategory.objects.filter(is_active=True)
    return render(request, "campaigns/campaign_list.html", {
        "campaigns": campaigns,
        "categories": categories,
        "promoter_types": Campaign.PromoterType.choices,
        "selected_category": category_id,
        "selected_type": promoter_type,
        "q": q or "",
    })


def campaign_detail(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    user_proposal = None
    if request.user.is_authenticated and request.user.is_promoter:
        try:
            profile = request.user.promoter_profile
            user_proposal = campaign.proposals.filter(promoter=profile).first()
        except Exception:
            pass
    return render(request, "campaigns/campaign_detail.html", {
        "campaign": campaign,
        "user_proposal": user_proposal,
    })


@company_required
@profile_required
def create_campaign(request):
    profile = request.user.company_profile
    if request.method == "POST":
        form = CampaignForm(request.POST, request.FILES)
        if form.is_valid():
            campaign = form.save(commit=False)
            campaign.company = profile
            campaign.status = Campaign.Status.DRAFT
            campaign.save()
            messages.success(request, f"Campanha '{campaign.name}' criada como rascunho.")
            return redirect("campaigns:my_campaigns")
    else:
        form = CampaignForm()
    return render(request, "campaigns/campaign_form.html", {"form": form, "action": "Criar"})


@campaign_owner_required
def edit_campaign(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    if campaign.status not in [Campaign.Status.DRAFT, Campaign.Status.OPEN]:
        messages.error(request, "Não é possível editar uma campanha em andamento.")
        return redirect("campaigns:my_campaigns")
    if request.method == "POST":
        form = CampaignForm(request.POST, request.FILES, instance=campaign)
        if form.is_valid():
            form.save()
            messages.success(request, "Campanha atualizada com sucesso!")
            return redirect("campaigns:my_campaigns")
    else:
        form = CampaignForm(instance=campaign)
    return render(request, "campaigns/campaign_form.html", {
        "form": form, "action": "Editar", "campaign": campaign
    })


@campaign_owner_required
def publish_campaign(request, pk):
    from plans.services import get_subscription
    campaign = get_object_or_404(Campaign, pk=pk)
    if campaign.status != Campaign.Status.DRAFT:
        messages.error(request, "Apenas rascunhos podem ser publicados.")
        return redirect("campaigns:my_campaigns")

    sub = get_subscription(campaign.company)
    if not sub.can_create_campaign():
        messages.error(
            request,
            f"Você atingiu o limite de {sub.plan.max_campaigns} campanhas/mês do plano "
            f"{sub.plan.name}. Faça upgrade para publicar mais.",
        )
        return redirect("plans:list")

    campaign.status = Campaign.Status.OPEN
    campaign.save(update_fields=["status"])
    sub.campaigns_used_this_month += 1
    sub.save(update_fields=["campaigns_used_this_month", "updated_at"])
    messages.success(
        request,
        f"Campanha '{campaign.name}' publicada! Comissão atual por lado: {int(sub.get_commission_rate() * 100)}%.",
    )
    return redirect("campaigns:my_campaigns")


@campaign_owner_required
def feature_campaign(request, pk):
    from plans.services import get_subscription
    campaign = get_object_or_404(Campaign, pk=pk)
    sub = get_subscription(campaign.company)
    if not sub.plan.can_feature_campaigns:
        messages.error(request, "Destacar campanhas está disponível nos planos Essential e Deluxe Plus.")
        return redirect("plans:list")
    campaign.is_featured = not campaign.is_featured
    campaign.save(update_fields=["is_featured"])
    messages.success(request, "Destaque atualizado.")
    return redirect("campaigns:my_campaigns")


@campaign_owner_required
def cancel_campaign(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    if campaign.status in [Campaign.Status.DRAFT, Campaign.Status.OPEN]:
        campaign.status = Campaign.Status.CANCELLED
        campaign.save(update_fields=["status"])
        messages.success(request, "Campanha cancelada.")
    else:
        messages.error(request, "Esta campanha não pode ser cancelada.")
    return redirect("campaigns:my_campaigns")


@company_required
@profile_required
def my_campaigns(request):
    profile = request.user.company_profile
    campaigns = Campaign.objects.filter(company=profile).select_related("category")
    return render(request, "campaigns/company_campaigns.html", {"campaigns": campaigns})
