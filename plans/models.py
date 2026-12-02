"""
plans/models.py — Planos de assinatura para empresas.
"""
from decimal import Decimal

from django.db import models
from django.utils import timezone
from core.models import TimeStampedModel


class Plan(TimeStampedModel):

    class PlanType(models.TextChoices):
        FREE = "free", "Free"
        ESSENTIAL = "essential", "Essential"
        DELUXE = "deluxe", "Deluxe Plus"

    name = models.CharField(max_length=50, verbose_name="Nome")
    plan_type = models.CharField(
        max_length=20, choices=PlanType.choices,
        unique=True, verbose_name="Tipo"
    )
    price = models.DecimalField(
        max_digits=8, decimal_places=2,
        default=Decimal("0.00"), verbose_name="Preço mensal (R$)"
    )
    max_campaigns = models.PositiveIntegerField(
        null=True, blank=True,
        verbose_name="Máximo de campanhas por mês (null = ilimitado)"
    )
    can_see_insights = models.BooleanField(
        default=True, verbose_name="Pode ver insights"
    )
    can_feature_campaigns = models.BooleanField(
        default=False, verbose_name="Pode destacar campanhas"
    )
    access_verified_influencers = models.BooleanField(
        default=False, verbose_name="Acesso a influenciadores verificados"
    )
    is_active = models.BooleanField(default=True, verbose_name="Ativo")

    class Meta:
        verbose_name = "Plano"
        verbose_name_plural = "Planos"
        ordering = ["price"]

    def __str__(self):
        return f"{self.name} — R$ {self.price}/mês"


class CompanySubscription(TimeStampedModel):

    class Status(models.TextChoices):
        ACTIVE = "active", "Ativa"
        CANCELLED = "cancelled", "Cancelada"
        EXPIRED = "expired", "Expirada"

    company = models.OneToOneField(
        "companies.CompanyProfile",
        on_delete=models.CASCADE,
        related_name="subscription",
        verbose_name="Empresa"
    )
    plan = models.ForeignKey(
        Plan, on_delete=models.PROTECT,
        related_name="subscriptions",
        verbose_name="Plano"
    )
    status = models.CharField(
        max_length=20, choices=Status.choices,
        default=Status.ACTIVE, verbose_name="Status"
    )
    started_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Início"
    )
    expires_at = models.DateTimeField(
        null=True, blank=True, verbose_name="Expira em"
    )
    campaigns_used_this_month = models.PositiveIntegerField(
        default=0, verbose_name="Campanhas usadas este mês"
    )
    period_start = models.DateField(
        default=timezone.localdate, verbose_name="Início do mês de referência"
    )

    class Meta:
        verbose_name = "Assinatura"
        verbose_name_plural = "Assinaturas"

    def __str__(self):
        return f"{self.company.company_name} — {self.plan.name}"

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE

    def refresh_period(self):
        """Zera o contador de campanhas quando vira o mês."""
        today = timezone.localdate()
        if (self.period_start.year, self.period_start.month) != (today.year, today.month):
            self.campaigns_used_this_month = 0
            self.period_start = today
            self.save(update_fields=["campaigns_used_this_month", "period_start", "updated_at"])

    def can_create_campaign(self):
        if self.plan.max_campaigns is None:
            return True
        return self.campaigns_used_this_month < self.plan.max_campaigns

    def campaigns_remaining(self):
        if self.plan.max_campaigns is None:
            return 999
        return max(0, self.plan.max_campaigns - self.campaigns_used_this_month)

    def get_commission_rate(self):
        """Comissão progressiva (por lado) baseada em campanhas do mês."""
        used = self.campaigns_used_this_month
        if used <= 3:
            return 0.10
        elif used <= 6:
            return 0.08
        elif used <= 10:
            return 0.06
        else:
            return 0.04
