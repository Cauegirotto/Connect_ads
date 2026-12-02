"""
payments/models.py — Carteira, pagamentos e transações simuladas.
"""

from decimal import Decimal

from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class Wallet(TimeStampedModel):
    """
    Carteira financeira de cada usuário (empresa ou divulgador).
    Centraliza saldo disponível, bloqueado e total sacado.
    """

    user = models.OneToOneField(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="wallet",
        verbose_name="Usuário",
    )
    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Saldo disponível (R$)",
    )
    held_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Saldo retido (R$)",
    )
    total_withdrawn = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Total sacado (R$)",
    )

    class Meta:
        verbose_name = "Carteira"
        verbose_name_plural = "Carteiras"

    def __str__(self):
        return f"Carteira de {self.user.full_name} — R$ {self.balance}"

    def credit(self, amount):
        """Adiciona valor ao saldo disponível."""
        self.balance += amount
        self.save(update_fields=["balance", "updated_at"])

    def debit(self, amount):
        """Remove valor do saldo disponível."""
        if self.balance < amount:
            raise ValueError("Saldo insuficiente.")
        self.balance -= amount
        self.save(update_fields=["balance", "updated_at"])

    def hold(self, amount):
        """Move valor do saldo disponível para retido (aguardando aprovação)."""
        self.debit(amount)
        self.held_balance += amount
        self.save(update_fields=["held_balance", "updated_at"])

    def release_held(self, amount):
        """Libera valor retido para o saldo disponível."""
        if self.held_balance < amount:
            raise ValueError("Saldo retido insuficiente.")
        self.held_balance -= amount
        self.balance += amount
        self.save(update_fields=["balance", "held_balance", "updated_at"])


class Payment(TimeStampedModel):
    """
    Registro de pagamento por campanha aprovada.
    Gerado quando uma proposta é aprovada e a entrega é concluída.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pendente"
        HELD = "held", "Retido"
        RELEASED = "released", "Liberado"
        REFUNDED = "refunded", "Estornado"
        CANCELLED = "cancelled", "Cancelado"

    proposal = models.OneToOneField(
        "proposals.Proposal",
        on_delete=models.CASCADE,
        related_name="payment",
        verbose_name="Proposta",
    )

    # Valores
    gross_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Valor bruto (R$)",
    )
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal("0.10"),
        verbose_name="Taxa de comissão",
    )
    company_fee_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        verbose_name="Taxa cobrada da empresa (R$)",
    )
    promoter_fee_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        verbose_name="Taxa descontada do divulgador (R$)",
    )
    company_total = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        verbose_name="Total pago pela empresa (R$)",
    )
    commission_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Receita total da plataforma (R$)",
    )
    net_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Valor líquido para o divulgador (R$)",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Status",
    )
    released_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Liberado em",
    )
    notes = models.TextField(blank=True, verbose_name="Observações")

    class Meta:
        verbose_name = "Pagamento"
        verbose_name_plural = "Pagamentos"
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"Pagamento #{self.pk} — {self.proposal.campaign.name} "
            f"[{self.get_status_display()}]"
        )

    def calculate_amounts(self, rate=None):
        """
        Taxa nos dois lados:
          empresa paga   = bruto + bruto*taxa
          divulgador recebe = bruto - bruto*taxa
          plataforma fica com a soma das duas taxas.
        """
        from decimal import Decimal
        rate = Decimal(str(rate if rate is not None else settings.PLATFORM_COMMISSION_RATE))
        gross = Decimal(self.gross_amount)
        fee = round(gross * rate, 2)
        self.commission_rate = rate
        self.company_fee_amount = fee
        self.promoter_fee_amount = fee
        self.company_total = round(gross + fee, 2)
        self.net_amount = round(gross - fee, 2)
        self.commission_amount = round(fee * 2, 2)

    def save(self, *args, **kwargs):
        # Garante que os valores derivados estejam sempre corretos
        if not self.commission_amount:
            self.calculate_amounts()
        super().save(*args, **kwargs)


class Transaction(TimeStampedModel):
    """
    Log de todas as movimentações financeiras na plataforma.
    Garante rastreabilidade de cada operação.
    """

    class TransactionType(models.TextChoices):
        DEPOSIT = "deposit", "Depósito"
        PAYMENT_HOLD = "payment_hold", "Retenção de pagamento"
        PAYMENT_RELEASE = "payment_release", "Liberação de pagamento"
        COMMISSION = "commission", "Comissão da plataforma"
        REFUND = "refund", "Estorno"
        WITHDRAWAL = "withdrawal", "Saque"

    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name="transactions",
        verbose_name="Carteira",
    )
    payment = models.ForeignKey(
        Payment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions",
        verbose_name="Pagamento relacionado",
    )
    transaction_type = models.CharField(
        max_length=30,
        choices=TransactionType.choices,
        verbose_name="Tipo",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Valor (R$)",
    )
    balance_after = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Saldo após transação (R$)",
    )
    description = models.CharField(max_length=255, verbose_name="Descrição")

    class Meta:
        verbose_name = "Transação"
        verbose_name_plural = "Transações"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_transaction_type_display()} — R$ {self.amount} ({self.wallet.user.full_name})"
