"""
tests/test_accounts.py — Testes de autenticação e perfis.
"""
import pytest
from django.test import Client, TestCase
from django.urls import reverse
from accounts.models import User


class TestUserRegistration(TestCase):
    def setUp(self):
        self.client = Client()

    def test_register_company(self):
        response = self.client.post(reverse("accounts:register"), {
            "email": "empresa@test.com",
            "full_name": "Empresa Teste",
            "role": "company",
            "password1": "senhaSegura123!",
            "password2": "senhaSegura123!",
        })
        self.assertEqual(User.objects.filter(email="empresa@test.com").count(), 1)
        user = User.objects.get(email="empresa@test.com")
        self.assertEqual(user.role, User.Role.COMPANY)

    def test_register_promoter(self):
        response = self.client.post(reverse("accounts:register"), {
            "email": "div@test.com",
            "full_name": "Divulgador Teste",
            "role": "promoter",
            "password1": "senhaSegura123!",
            "password2": "senhaSegura123!",
        })
        self.assertEqual(User.objects.filter(email="div@test.com").count(), 1)

    def test_duplicate_email_blocked(self):
        User.objects.create_user(email="dup@test.com", full_name="X", role="company", password="123")
        response = self.client.post(reverse("accounts:register"), {
            "email": "dup@test.com",
            "full_name": "Outro",
            "role": "company",
            "password1": "senhaSegura123!",
            "password2": "senhaSegura123!",
        })
        self.assertEqual(User.objects.filter(email="dup@test.com").count(), 1)

    def test_login(self):
        User.objects.create_user(email="login@test.com", full_name="Login", role="company", password="senhaSegura123!")
        response = self.client.post(reverse("accounts:login"), {
            "username": "login@test.com",
            "password": "senhaSegura123!",
        })
        self.assertEqual(response.status_code, 302)
