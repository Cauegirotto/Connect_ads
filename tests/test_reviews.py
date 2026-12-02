"""
tests/test_reviews.py
"""
import datetime
from decimal import Decimal
from django.test import Client, TestCase
from django.urls import reverse
from accounts.models import User
from campaigns.models import Campaign
from companies.models import CompanyProfile
from deliveries.models import Delivery
from promoters.models import PromoterProfile
from proposals.models import Proposal
from reviews.models import Review


def full_setup():
    co_user = User.objects.create_user(email="c@r.com", full_name="C", role=User.Role.COMPANY, password="x")
    co = CompanyProfile.objects.create(user=co_user, company_name="C")
    pr_user = User.objects.create_user(email="p@r.com", full_name="P", role=User.Role.PROMOTER, password="x")
    pr = PromoterProfile.objects.create(user=pr_user, promoter_type="micro_influencer")
    today = datetime.date.today()
    camp = Campaign.objects.create(
        company=co, name="C", product_service="P", description="D", objective="O",
        promoter_type="any", budget=Decimal("500"), promoters_needed=1,
        start_date=today, end_date=today + datetime.timedelta(days=10),
        status=Campaign.Status.OPEN,
    )
    proposal = Proposal.objects.create(
        campaign=camp, promoter=pr, cover_letter="X",
        proposed_value=Decimal("100"), estimated_delivery_days=7,
        status=Proposal.Status.APPROVED,
    )
    Delivery.objects.create(
        proposal=proposal, title="T", description="D",
        status=Delivery.Status.APPROVED,
    )
    return co_user, pr_user, proposal


class TestReviews(TestCase):
    def setUp(self):
        self.client = Client()
        self.co_user, self.pr_user, self.proposal = full_setup()

    def test_company_can_review_promoter(self):
        self.client.force_login(self.co_user)
        self.client.post(reverse("reviews:create", kwargs={"proposal_pk": self.proposal.pk}), {
            "rating": 5,
            "comment": "Excelente trabalho!",
        })
        self.assertEqual(Review.objects.filter(
            proposal=self.proposal,
            review_type=Review.ReviewType.COMPANY_TO_PROMOTER
        ).count(), 1)

    def test_duplicate_review_blocked(self):
        self.client.force_login(self.co_user)
        for _ in range(2):
            self.client.post(reverse("reviews:create", kwargs={"proposal_pk": self.proposal.pk}), {
                "rating": 4, "comment": "Bom"
            })
        self.assertEqual(Review.objects.filter(proposal=self.proposal).count(), 1)

    def test_review_updates_promoter_reputation(self):
        self.client.force_login(self.co_user)
        self.client.post(reverse("reviews:create", kwargs={"proposal_pk": self.proposal.pk}), {
            "rating": 5, "comment": "Top"
        })
        self.proposal.promoter.refresh_from_db()
        self.assertEqual(self.proposal.promoter.average_rating, Decimal("5.00"))
