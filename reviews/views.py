"""
reviews/views.py
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from deliveries.models import Delivery
from proposals.models import Proposal
from .forms import ReviewForm
from .models import Review


@login_required
def create_review(request, proposal_pk):
    proposal = get_object_or_404(Proposal, pk=proposal_pk, status=Proposal.Status.APPROVED)
    user = request.user

    # Determine review type and target
    if user.is_company and proposal.campaign.company.user == user:
        review_type = Review.ReviewType.COMPANY_TO_PROMOTER
        target_profile = proposal.promoter
        target_field = "reviewed_promoter"
    elif user.is_promoter and proposal.promoter.user == user:
        review_type = Review.ReviewType.PROMOTER_TO_COMPANY
        target_profile = proposal.campaign.company
        target_field = "reviewed_company"
    else:
        raise PermissionDenied

    # Check if already reviewed
    if Review.objects.filter(proposal=proposal, review_type=review_type).exists():
        messages.warning(request, "Você já avaliou esta campanha.")
        return redirect("dashboard:home")

    # Only allow after delivery is approved
    has_approved_delivery = Delivery.objects.filter(
        proposal=proposal, status=Delivery.Status.APPROVED
    ).exists()
    if not has_approved_delivery:
        messages.error(request, "Você só pode avaliar após a entrega ser aprovada.")
        return redirect("dashboard:home")

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.proposal = proposal
            review.reviewer = user
            review.review_type = review_type
            setattr(review, target_field, target_profile)
            review.save()
            messages.success(request, "Avaliação enviada com sucesso!")
            return redirect("dashboard:home")
    else:
        form = ReviewForm()
    return render(request, "reviews/review_form.html", {
        "form": form,
        "proposal": proposal,
        "review_type": review_type,
    })
