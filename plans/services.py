"""
plans/services.py
"""
from decimal import Decimal

from django.conf import settings

from .models import CompanySubscription, Plan


def get_subscription(company):
    """Retorna a assinatura da empresa; cria uma Free se não existir."""
    try:
        sub = company.subscription
    except CompanySubscription.DoesNotExist:
        plan, _ = Plan.objects.get_or_create(
            plan_type=Plan.PlanType.FREE,
            defaults={"name": "Free", "price": 0, "max_campaigns": 4},
        )
        sub = CompanySubscription.objects.create(company=company, plan=plan)
    sub.refresh_period()
    return sub


def get_commission_rate(company):
    """Taxa aplicada a CADA lado (empresa e divulgador) da transação."""
    if company is None:
        return Decimal(str(settings.PLATFORM_COMMISSION_RATE))
    return Decimal(str(get_subscription(company).get_commission_rate()))
