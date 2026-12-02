"""
payments/admin.py
"""
from django.contrib import admin
from .models import Payment, Transaction, Wallet


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ["user", "balance", "held_balance", "total_withdrawn", "updated_at"]
    search_fields = ["user__full_name", "user__email"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        "proposal", "gross_amount", "commission_amount",
        "net_amount", "status", "released_at",
    ]
    list_filter = ["status"]
    search_fields = ["proposal__campaign__name", "proposal__promoter__user__full_name"]
    readonly_fields = ["created_at", "updated_at", "released_at"]
    actions = ["release_payments"]

    @admin.action(description="💰 Liberar pagamentos selecionados")
    def release_payments(self, request, queryset):
        from payments.services import PaymentService
        for payment in queryset.filter(status=Payment.Status.HELD):
            PaymentService.release_payment(payment)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = [
        "wallet", "transaction_type", "amount", "balance_after",
        "description", "created_at",
    ]
    list_filter = ["transaction_type"]
    search_fields = ["wallet__user__full_name", "description"]
    readonly_fields = ["created_at", "updated_at"]
