"""
tests/test_permissions.py — Testes de controle de acesso.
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


def make_user(email, role, password="test123"):
    return User.objects.create_user(email=email, full_name="Test", role=role, password=password)


def make_campaign(company_profile):
    today = datetime.date.today()
    return Campaign.objects.create(
        company=company_profile, name="C", product_service="P",
        description="D", objective="O", promoter_type="any",
        budget=Decimal("500"), promoters_needed=1,
        start_date=today, end_date=today + datetime.timedelta(days=10),
        status=Campaign.Status.OPEN,
    )


class TestAccessControl(TestCase):
    def setUp(self):
        self.client = Client()
        self.co_user = make_user("co@t.com", User.Role.COMPANY)
        self.co = CompanyProfile.objects.create(user=self.co_user, company_name="Co")
        self.pr_user = make_user("pr@t.com", User.Role.PROMOTER)
        self.pr = PromoterProfile.objects.create(user=self.pr_user, promoter_type="micro_influencer")
        self.campaign = make_campaign(self.co)

    def test_unauthenticated_redirected_from_dashboard(self):
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/entrar/", response["Location"])

    def test_promoter_blocked_from_campaign_creation(self):
        self.client.force_login(self.pr_user)
        response = self.client.get(reverse("campaigns:create"))
        self.assertEqual(response.status_code, 403)

    def test_company_blocked_from_sending_proposal(self):
        self.client.force_login(self.co_user)
        response = self.client.get(reverse("proposals:send", kwargs={"campaign_pk": self.campaign.pk}))
        self.assertEqual(response.status_code, 403)

    def test_wrong_company_cannot_edit_campaign(self):
        other_co_user = make_user("other@t.com", User.Role.COMPANY)
        CompanyProfile.objects.create(user=other_co_user, company_name="Other")
        self.client.force_login(other_co_user)
        response = self.client.get(reverse("campaigns:edit", kwargs={"pk": self.campaign.pk}))
        self.assertEqual(response.status_code, 403)

    def test_company_can_access_own_campaign_edit(self):
        self.client.force_login(self.co_user)
        response = self.client.get(reverse("campaigns:edit", kwargs={"pk": self.campaign.pk}))
        self.assertEqual(response.status_code, 200)

    def test_promoter_blocked_from_company_deliveries(self):
        self.client.force_login(self.pr_user)
        response = self.client.get(reverse("deliveries:company_list"))
        self.assertEqual(response.status_code, 403)

    def test_company_blocked_from_promoter_deliveries(self):
        self.client.force_login(self.co_user)
        response = self.client.get(reverse("deliveries:promoter_list"))
        self.assertEqual(response.status_code, 403)

    def test_wrong_promoter_cannot_approve_own_proposal(self):
        """Promoter cannot approve their own proposal (only company can)."""
        proposal = Proposal.objects.create(
            campaign=self.campaign, promoter=self.pr,
            cover_letter="X", proposed_value=Decimal("100"),
            estimated_delivery_days=7,
        )
        self.client.force_login(self.pr_user)
        response = self.client.post(reverse("proposals:approve", kwargs={"pk": proposal.pk}))
        self.assertEqual(response.status_code, 403)
