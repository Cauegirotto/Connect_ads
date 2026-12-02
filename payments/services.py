"""
payments/services.py — Servicos de pagamento simulado, carteira e notificacoes.
"""
from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from plans.services import get_commission_rate
from .models import Payment, Transaction, Wallet


class WalletService:

    @staticmethod
    def get_or_create_wallet(user):
        wallet, _ = Wallet.objects.get_or_create(user=user)
        return wallet

    @staticmethod
    def simulated_deposit(user, amount: Decimal, description="Depósito simulado"):
        """Crédito simulado (no MVP não há gateway real)."""
        wallet = WalletService.get_or_create_wallet(user)
        wallet.credit(amount)
        return Transaction.objects.create(
            wallet=wallet,
            transaction_type=Transaction.TransactionType.DEPOSIT,
            amount=amount,
            balance_after=wallet.balance,
            description=description,
        )

    @staticmethod
    def hold_funds(user, amount: Decimal, description: str, payment=None):
        """Retém o valor. Se faltar saldo, simula o depósito da diferença."""
        wallet = WalletService.get_or_create_wallet(user)
        if wallet.balance < amount:
            WalletService.simulated_deposit(
                user, amount - wallet.balance, "Depósito simulado para cobrir a campanha"
            )
            wallet.refresh_from_db()
        wallet.hold(amount)
        return Transaction.objects.create(
            wallet=wallet,
            payment=payment,
            transaction_type=Transaction.TransactionType.PAYMENT_HOLD,
            amount=amount,
            balance_after=wallet.balance,
            description=description,
        )

    @staticmethod
    def release_to_promoter(promoter_user, amount: Decimal, payment):
        wallet = WalletService.get_or_create_wallet(promoter_user)
        wallet.credit(amount)
        return Transaction.objects.create(
            wallet=wallet,
            payment=payment,
            transaction_type=Transaction.TransactionType.PAYMENT_RELEASE,
            amount=amount,
            balance_after=wallet.balance,
            description=f"Pagamento recebido — campanha: {payment.proposal.campaign.name}",
        )


class PaymentService:
    """
    Fluxo simulado (escrow):
      1. Proposta aprovada  -> empresa tem (valor + taxa) retido na carteira.
      2. Entrega aprovada   -> divulgador recebe (valor - taxa); plataforma fica com as duas taxas.
      3. Entrega recusada   -> estorno integral para a empresa.
    """

    @staticmethod
    def preview(gross, rate):
        """Usado para mostrar ao divulgador quanto vai receber antes de aceitar."""
        gross = Decimal(str(gross))
        rate = Decimal(str(rate))
        fee = round(gross * rate, 2)
        return {
            "gross": gross,
            "rate": rate,
            "fee": fee,
            "company_total": round(gross + fee, 2),
            "net": round(gross - fee, 2),
        }

    @staticmethod
    @transaction.atomic
    def create_payment(proposal):
        if Payment.objects.filter(proposal=proposal).exists():
            return proposal.payment

        company = proposal.campaign.company
        rate = get_commission_rate(company)
        payment = Payment(
            proposal=proposal,
            gross_amount=proposal.proposed_value,
            status=Payment.Status.HELD,
        )
        payment.calculate_amounts(rate)
        payment.save()

        WalletService.hold_funds(
            user=company.user,
            amount=payment.company_total,
            description=f"Retenção (valor + taxa) — {proposal.campaign.name}",
            payment=payment,
        )

        NotificationService.send(
            recipient=proposal.promoter.user,
            notification_type="payment_held",
            title="Pagamento garantido e retido",
            message=(
                f"A empresa já depositou o valor da campanha. "
                f"Você receberá R$ {payment.net_amount:.2f} após a aprovação da entrega."
            ),
        )
        return payment

    @staticmethod
    @transaction.atomic
    def release_payment(payment):
        if payment.status != Payment.Status.HELD:
            raise ValueError(f"Pagamento não está retido (status: {payment.status})")

        company_user = payment.proposal.campaign.company.user
        promoter_user = payment.proposal.promoter.user
        company_wallet = WalletService.get_or_create_wallet(company_user)

        # Tira da empresa o valor retido (valor + taxa dela)
        company_wallet.held_balance -= payment.company_total
        company_wallet.save(update_fields=["held_balance", "updated_at"])

        # Divulgador recebe o líquido
        WalletService.release_to_promoter(promoter_user, payment.net_amount, payment)

        # Registro das taxas (receita da plataforma) nos dois extratos
        Transaction.objects.create(
            wallet=company_wallet, payment=payment,
            transaction_type=Transaction.TransactionType.COMMISSION,
            amount=payment.company_fee_amount,
            balance_after=company_wallet.balance,
            description=f"Taxa ConnectAds (empresa) — {payment.proposal.campaign.name}",
        )
        promoter_wallet = WalletService.get_or_create_wallet(promoter_user)
        Transaction.objects.create(
            wallet=promoter_wallet, payment=payment,
            transaction_type=Transaction.TransactionType.COMMISSION,
            amount=payment.promoter_fee_amount,
            balance_after=promoter_wallet.balance,
            description=f"Taxa ConnectAds (divulgador) — {payment.proposal.campaign.name}",
        )

        payment.status = Payment.Status.RELEASED
        payment.released_at = timezone.now()
        payment.save(update_fields=["status", "released_at", "updated_at"])

        NotificationService.send(
            recipient=promoter_user,
            notification_type="payment_released",
            title="Pagamento liberado!",
            message=f"R$ {payment.net_amount:.2f} foram creditados na sua carteira.",
        )
        return payment

    @staticmethod
    @transaction.atomic
    def refund_payment(payment, reason: str = ""):
        if payment.status != Payment.Status.HELD:
            raise ValueError("Apenas pagamentos retidos podem ser estornados.")

        company_wallet = WalletService.get_or_create_wallet(
            payment.proposal.campaign.company.user
        )
        company_wallet.held_balance -= payment.company_total
        company_wallet.balance += payment.company_total
        company_wallet.save(update_fields=["balance", "held_balance", "updated_at"])

        Transaction.objects.create(
            wallet=company_wallet, payment=payment,
            transaction_type=Transaction.TransactionType.REFUND,
            amount=payment.company_total,
            balance_after=company_wallet.balance,
            description=f"Estorno integral — {payment.proposal.campaign.name}. {reason}",
        )
        payment.status = Payment.Status.REFUNDED
        payment.notes = reason
        payment.save(update_fields=["status", "notes", "updated_at"])
        return payment


class NotificationService:

    @staticmethod
    def send(recipient, notification_type: str, title: str, message: str, url: str = ""):
        from notifications.models import Notification
        return Notification.objects.create(
            recipient=recipient,
            notification_type=notification_type,
            title=title,
            message=message,
            url=url,
        )

    @staticmethod
    def send_proposal_received(proposal):
        NotificationService.send(
            recipient=proposal.campaign.company.user,
            notification_type="proposal_received",
            title="Nova proposta recebida",
            message=f"{proposal.promoter.user.full_name} enviou uma proposta para '{proposal.campaign.name}'.",
            url=f"/propostas/{proposal.pk}/",
        )

    @staticmethod
    def send_proposal_approved(proposal):
        NotificationService.send(
            recipient=proposal.promoter.user,
            notification_type="proposal_approved",
            title="Sua proposta foi aprovada!",
            message=f"{proposal.campaign.company.company_name} aprovou sua proposta para '{proposal.campaign.name}'.",
            url=f"/propostas/{proposal.pk}/",
        )

    @staticmethod
    def send_delivery_submitted(delivery):
        NotificationService.send(
            recipient=delivery.proposal.campaign.company.user,
            notification_type="delivery_submitted",
            title="Nova entrega submetida",
            message=f"{delivery.proposal.promoter.user.full_name} submeteu a entrega '{delivery.title}'.",
            url=f"/entregas/{delivery.pk}/",
        )

    @staticmethod
    def send_delivery_approved(delivery):
        NotificationService.send(
            recipient=delivery.proposal.promoter.user,
            notification_type="delivery_approved",
            title="Entrega aprovada!",
            message=f"A empresa aprovou sua entrega '{delivery.title}'. Pagamento em breve.",
            url=f"/entregas/{delivery.pk}/",
        )


class ReputationService:

    @staticmethod
    def update_promoter(promoter_profile):
        promoter_profile.update_reputation()

    @staticmethod
    def update_company(company_profile):
        company_profile.update_reputation()

    @staticmethod
    def increment_campaigns_completed(promoter_profile):
        promoter_profile.total_campaigns_completed += 1
        promoter_profile.save(update_fields=["total_campaigns_completed", "updated_at"])

    @staticmethod
    def increment_company_campaigns(company_profile):
        company_profile.total_campaigns += 1
        company_profile.save(update_fields=["total_campaigns", "updated_at"])
