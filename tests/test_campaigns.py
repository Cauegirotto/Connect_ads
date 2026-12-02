"""
tests/test_campaigns.py
"""
import datetime
from decimal import Decimal
from django.test import Client, TestCase
from django.urls import reverse
from accounts.models import User
from campaigns.models import Campaign, CampaignCategory
from companies.models import CompanyProfile


def make_company(email="co@test.com"):
    user = User.objects.create_user(email=email, full_name="Co", role=User.Role.COMPANY, password="test123")
    profile = CompanyProfile.objects.create(user=user, company_name="TestCo")
    return user, profile


class TestCampaignCreation(TestCase):
    def setUp(self):
        self.client = Client()
        self.user, self.profile = make_company()
        self.category = CampaignCategory.objects.create(name="Tech", slug="tech")

    def test_company_can_create_campaign(self):
        self.client.force_login(self.user)
        today = datetime.date.today()
        response = self.client.post(reverse("campaigns:create"), {
            "name": "Campanha Teste",
            "product_service": "Produto X",
            "description": "Descricao",
            "objective": "Objetivo",
            "promoter_type": "any",
            "budget": "1000.00",
            "promoters_needed": 2,
            "start_date": today,
            "end_date": today + datetime.timedelta(days=10),
        })
        self.assertEqual(Campaign.objects.filter(name="Campanha Teste").count(), 1)

    def test_promoter_cannot_create_campaign(self):
        promoter = User.objects.create_user(email="p@test.com", full_name="P", role=User.Role.PROMOTER, password="test123")
        self.client.force_login(promoter)
        response = self.client.get(reverse("campaigns:create"))
        self.assertEqual(response.status_code, 403)
