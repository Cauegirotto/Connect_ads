"""
tests/test_proposals.py
"""
import datetime
from decimal import Decimal
from django.test import Client, TestCase
from django.urls import reverse
from accounts.models import User
from campaigns.models import Campaign
from companies.models import CompanyProfile
from promoters.models import PromoterProfile
from proposals.models import Proposal


def make_company(email="co@test.com"):
    user = User.objects.create_user(email=email, full_name="Co", role=User.Role.COMPANY, password="test123")
    profile = CompanyProfile.objects.create(user=user, company_name="TestCo")
    return user, profile


def make_promoter(email="pr@test.com"):
    user = User.objects.create_user(email=email, full_name="Pr", role=User.Role.PROMOTER, password="test123")
    profile = PromoterProfile.objects.create(user=user, promoter_type="micro_influencer")
    return user, profile


def make_campaign(company_profile):
    today = datetime.date.today()
    return Campaign.objects.create(
        company=company_profile,
        name="Camp",
        product_service="P",
        description="D",
        objective="O",
        promoter_type="any",
        budget=Decimal("500"),
        budget_per_promoter=Decimal("100"),
        promoters_needed=5,
        start_date=today,
        end_date=today + datetime.timedelta(days=10),
        status=Campaign.Status.OPEN,
    )


class TestProposals(TestCase):
    def setUp(self):
        self.client = Client()
        self.co_user, self.co_profile = make_company()
        self.pr_user, self.pr_profile = make_promoter()
        self.campaign = make_campaign(self.co_profile)

    def test_promoter_can_send_proposal(self):
        self.client.force_login(self.pr_user)
        self.client.post(reverse("proposals:send", kwargs={"campaign_pk": self.campaign.pk}), {
            "cover_letter": "Quero participar",
            "proposed_value": "100.00",
            "estimated_delivery_days": 7,
            "approach": "Vou divulgar no Instagram.",
        })
        self.assertEqual(Proposal.objects.filter(campaign=self.campaign, promoter=self.pr_profile).count(), 1)

    def test_duplicate_proposal_blocked(self):
        Proposal.objects.create(
            campaign=self.campaign, promoter=self.pr_profile,
            cover_letter="X", proposed_value=Decimal("100"),
            estimated_delivery_days=7,
        )
        self.client.force_login(self.pr_user)
        response = self.client.get(reverse("proposals:send", kwargs={"campaign_pk": self.campaign.pk}))
        self.assertEqual(Proposal.objects.filter(campaign=self.campaign, promoter=self.pr_profile).count(), 1)

    def test_company_can_approve_proposal(self):
        proposal = Proposal.objects.create(
            campaign=self.campaign, promoter=self.pr_profile,
            cover_letter="X", proposed_value=Decimal("100"),
            estimated_delivery_days=7,
        )
        self.client.force_login(self.co_user)
        self.client.post(reverse("proposals:approve", kwargs={"pk": proposal.pk}))
        proposal.refresh_from_db()
        self.assertEqual(proposal.status, Proposal.Status.APPROVED)

    def test_company_cannot_approve_other_campaign_proposal(self):
        other_co_user, other_co = make_company("other@test.com")
        proposal = Proposal.objects.create(
            campaign=self.campaign, promoter=self.pr_profile,
            cover_letter="X", proposed_value=Decimal("100"),
            estimated_delivery_days=7,
        )
        self.client.force_login(other_co_user)
        response = self.client.post(reverse("proposals:approve", kwargs={"pk": proposal.pk}))
        self.assertEqual(response.status_code, 403)
