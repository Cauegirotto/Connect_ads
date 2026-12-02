"""
dashboard/views.py
"""
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from campaigns.models import Campaign
from deliveries.models import Delivery
from notifications.models import Notification
from payments.models import Payment, Transaction
from payments.services import WalletService
from proposals.models import Proposal


@login_required
def home(request):
    user = request.user
    if user.is_company:
        return company_dashboard(request)
    elif user.is_promoter:
        return promoter_dashboard(request)
    elif user.is_admin_user or user.is_staff:
        return admin_dashboard(request)
    return redirect("accounts:login")


@login_required
def company_dashboard(request):
    try:
        profile = request.user.company_profile
    except Exception:
        return redirect("companies:create_profile")

    campaigns = Campaign.objects.filter(company=profile)
    all_proposals = Proposal.objects.filter(campaign__company=profile)
    pending_deliveries = Delivery.objects.filter(
        proposal__campaign__company=profile,
        status__in=[Delivery.Status.SUBMITTED, Delivery.Status.UNDER_REVIEW],
    )
    notifications = Notification.objects.filter(recipient=request.user, is_read=False)[:5]

    wallet = WalletService.get_or_create_wallet(request.user)
    from plans.services import get_subscription
    subscription = get_subscription(profile)

    ctx = {
        "subscription": subscription,
        "commission_percent": int(subscription.get_commission_rate() * 100),
        "profile": profile,
        "total_campaigns": campaigns.count(),
        "open_campaigns": campaigns.filter(status=Campaign.Status.OPEN).count(),
        "in_progress_campaigns": campaigns.filter(status=Campaign.Status.IN_PROGRESS).count(),
        "completed_campaigns": campaigns.filter(status=Campaign.Status.COMPLETED).count(),
        "total_proposals": all_proposals.count(),
        "pending_proposals": all_proposals.filter(status=Proposal.Status.SENT).count(),
        "pending_deliveries_count": pending_deliveries.count(),
        "pending_deliveries": pending_deliveries[:5],
        "recent_campaigns": campaigns.order_by("-created_at")[:5],
        "recent_proposals": all_proposals.order_by("-created_at")[:5],
        "notifications": notifications,
        "wallet": wallet,
    }
    return render(request, "dashboard/company_dashboard.html", ctx)


@login_required
def promoter_dashboard(request):
    try:
        profile = request.user.promoter_profile
    except Exception:
        return redirect("promoters:create_profile")

    proposals = Proposal.objects.filter(promoter=profile)
    deliveries = Delivery.objects.filter(proposal__promoter=profile)
    notifications = Notification.objects.filter(recipient=request.user, is_read=False)[:5]
    wallet = WalletService.get_or_create_wallet(request.user)
    open_campaigns = Campaign.objects.filter(status=Campaign.Status.OPEN).order_by("-is_featured", "-created_at")[:6]

    ctx = {
        "profile": profile,
        "open_campaigns": open_campaigns,
        "sent_proposals": proposals.count(),
        "approved_proposals": proposals.filter(status=Proposal.Status.APPROVED).count(),
        "pending_deliveries": deliveries.filter(status=Delivery.Status.PENDING).count(),
        "approved_deliveries": deliveries.filter(status=Delivery.Status.APPROVED).count(),
        "wallet": wallet,
        "notifications": notifications,
        "recent_proposals": proposals.order_by("-created_at")[:5],
    }
    return render(request, "dashboard/promoter_dashboard.html", ctx)


@login_required
def admin_dashboard(request):
    from accounts.models import User
    from companies.models import CompanyProfile
    from promoters.models import PromoterProfile

    total_payments = Payment.objects.filter(status=Payment.Status.RELEASED)
    volume = sum(p.gross_amount for p in total_payments)
    commission = sum(p.commission_amount for p in total_payments)

    ctx = {
        "total_users": User.objects.count(),
        "total_companies": CompanyProfile.objects.count(),
        "total_promoters": PromoterProfile.objects.count(),
        "total_campaigns": Campaign.objects.count(),
        "open_campaigns": Campaign.objects.filter(status=Campaign.Status.OPEN).count(),
        "in_progress": Campaign.objects.filter(status=Campaign.Status.IN_PROGRESS).count(),
        "total_proposals": Proposal.objects.count(),
        "total_deliveries": Delivery.objects.count(),
        "pending_deliveries": Delivery.objects.filter(
            status__in=[Delivery.Status.SUBMITTED, Delivery.Status.UNDER_REVIEW]
        )[:10],
        "volume_simulated": volume,
        "commission_simulated": commission,
        "recent_users": User.objects.order_by("-created_at")[:5],
        "recent_campaigns": Campaign.objects.order_by("-created_at")[:5],
    }
    return render(request, "dashboard/admin_dashboard.html", ctx)
