"""
payments/views.py
"""
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render

from core.decorators import company_required, promoter_required

from .models import Payment, Transaction, Wallet
from .services import WalletService


@login_required
def wallet(request):
    w = WalletService.get_or_create_wallet(request.user)
    transactions = Transaction.objects.filter(wallet=w).order_by("-created_at")[:50]
    if request.user.is_company:
        total_label = "Total investido"
        total_value = Payment.objects.filter(
            proposal__campaign__company__user=request.user,
            status=Payment.Status.RELEASED,
        ).aggregate(s=Sum("company_total"))["s"]
    else:
        total_label = "Total recebido"
        total_value = Transaction.objects.filter(
            wallet=w, transaction_type=Transaction.TransactionType.PAYMENT_RELEASE,
        ).aggregate(s=Sum("amount"))["s"]
    return render(request, "payments/wallet.html", {
        "wallet": w,
        "transactions": transactions,
        "total_label": total_label,
        "total_value": total_value or 0,
    })


# ---------------------------------------------------------------------------
# Telas de demonstração: crédito (empresa) e saque (divulgador).
# Nenhum dado de pagamento é enviado ao servidor; o botão final só avisa
# que a versão é de demonstração.
# ---------------------------------------------------------------------------


@company_required
def add_credit(request):
    w = WalletService.get_or_create_wallet(request.user)
    return render(request, "payments/add_credit.html", {
        "wallet": w,
        "installments": range(1, 13),
        "quick_values": [500, 1000, 2500, 5000],
    })


@promoter_required
def withdraw(request):
    w = WalletService.get_or_create_wallet(request.user)
    released = (
        Payment.objects.filter(
            proposal__promoter__user=request.user, status=Payment.Status.RELEASED
        )
        .select_related("proposal__campaign__company")
        .order_by("-updated_at")
    )
    return render(request, "payments/withdraw.html", {
        "wallet": w,
        "released": released,
        "total_released": released.aggregate(s=Sum("net_amount"))["s"] or 0,
    })
