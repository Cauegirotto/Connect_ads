"""
plans/views.py
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from core.decorators import company_required
from .models import Plan, CompanySubscription


def plans_list(request):
    plans = Plan.objects.filter(is_active=True).order_by("price")
    current_plan = None
    if request.user.is_authenticated and request.user.is_company:
        try:
            current_plan = request.user.company_profile.subscription
        except Exception:
            pass
    return render(request, "plans/plans_list.html", {
        "plans": plans,
        "current_plan": current_plan,
    })


@company_required
def subscribe(request, plan_type):
    plan = get_object_or_404(Plan, plan_type=plan_type, is_active=True)
    company = request.user.company_profile

    sub, created = CompanySubscription.objects.get_or_create(
        company=company,
        defaults={"plan": plan, "status": CompanySubscription.Status.ACTIVE}
    )
    if not created:
        sub.plan = plan
        sub.status = CompanySubscription.Status.ACTIVE
        sub.save(update_fields=["plan", "status", "updated_at"])

    messages.success(request, f"Plano {plan.name} ativado com sucesso!")
    return redirect("dashboard:home")
