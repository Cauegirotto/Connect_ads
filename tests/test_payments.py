"""
tests/test_payments.py — escrow simulado com taxa nos dois lados.
"""
import datetime
from decimal import Decimal

from django.test import TestCase

from accounts.models import User
from campaigns.models import Campaign
from companies.models import CompanyProfile
from payments.models import Payment, Transaction, Wallet
from payments.services import PaymentService
from plans.models import CompanySubscription, Plan
from plans.services import get_commission_rate, get_subscription
from promoters.models import PromoterProfile
from proposals.models import Proposal


def setup_flow(value="100.00"):
    co_user = User.objects.create_user(email="c@t.com", full_name="C", role=User.Role.COMPANY, password="x")
    co = CompanyProfile.objects.create(user=co_user, company_name="C")
    pr_user = User.objects.create_user(email="p@t.com", full_name="P", role=User.Role.PROMOTER, password="x")
    pr = PromoterProfile.objects.create(user=pr_user, promoter_type="micro_influencer")
    today = datetime.date.today()
    camp = Campaign.objects.create(
        company=co, name="C", product_service="P", description="D", objective="O",
        promoter_type="any", budget=Decimal("1000"), promoters_needed=5,
        start_date=today, end_date=today + datetime.timedelta(days=10),
        status=Campaign.Status.OPEN,
    )
    proposal = Proposal.objects.create(
        campaign=camp, promoter=pr, cover_letter="X",
        proposed_value=Decimal(value), estimated_delivery_days=7,
    )
    return proposal, co, co_user, pr_user


class TestTwoSidedFees(TestCase):
    def test_preview_example_100_reais(self):
        p = PaymentService.preview("100.00", "0.10")
        self.assertEqual(p["fee"], Decimal("10.00"))
        self.assertEqual(p["company_total"], Decimal("110.00"))
        self.assertEqual(p["net"], Decimal("90.00"))

    def test_approval_holds_value_plus_company_fee(self):
        proposal, co, co_user, pr_user = setup_flow("100.00")
        proposal.approve()                      # signal cria o pagamento
        payment = Payment.objects.get(proposal=proposal)
        self.assertEqual(payment.status, Payment.Status.HELD)
        self.assertEqual(payment.company_total, Decimal("110.00"))
        self.assertEqual(payment.net_amount, Decimal("90.00"))
        self.assertEqual(payment.commission_amount, Decimal("20.00"))
        self.assertEqual(Wallet.objects.get(user=co_user).held_balance, Decimal("110.00"))

    def test_release_pays_promoter_net_and_clears_company_hold(self):
        proposal, co, co_user, pr_user = setup_flow("100.00")
        proposal.approve()
        payment = Payment.objects.get(proposal=proposal)
        PaymentService.release_payment(payment)
        payment.refresh_from_db()
        self.assertEqual(payment.status, Payment.Status.RELEASED)
        self.assertEqual(Wallet.objects.get(user=pr_user).balance, Decimal("90.00"))
        self.assertEqual(Wallet.objects.get(user=co_user).held_balance, Decimal("0.00"))
        self.assertEqual(Transaction.objects.filter(payment=payment, transaction_type="commission").count(), 2)

    def test_refund_returns_full_amount_to_company(self):
        proposal, co, co_user, pr_user = setup_flow("100.00")
        proposal.approve()
        payment = Payment.objects.get(proposal=proposal)
        before = Wallet.objects.get(user=co_user).balance
        PaymentService.refund_payment(payment, "teste")
        self.assertEqual(Wallet.objects.get(user=co_user).balance, before + Decimal("110.00"))
        self.assertEqual(Wallet.objects.get(user=co_user).held_balance, Decimal("0.00"))

    def test_cannot_release_twice(self):
        proposal, *_ = setup_flow()
        proposal.approve()
        payment = Payment.objects.get(proposal=proposal)
        PaymentService.release_payment(payment)
        with self.assertRaises(ValueError):
            PaymentService.release_payment(payment)


class TestProgressiveCommission(TestCase):
    def test_tiers(self):
        _, co, *_ = setup_flow()
        sub = get_subscription(co)
        for used, expected in [(0, "0.10"), (3, "0.10"), (4, "0.08"), (6, "0.08"),
                               (7, "0.06"), (10, "0.06"), (11, "0.04"), (30, "0.04")]:
            sub.campaigns_used_this_month = used
            self.assertEqual(Decimal(str(sub.get_commission_rate())), Decimal(expected), used)

    def test_plan_limits(self):
        _, co, *_ = setup_flow()
        free = Plan.objects.create(name="Free", plan_type="free", max_campaigns=4)
        sub = CompanySubscription.objects.create(company=co, plan=free)
        sub.campaigns_used_this_month = 4
        self.assertFalse(sub.can_create_campaign())
        deluxe = Plan.objects.create(name="Deluxe Plus", plan_type="deluxe", max_campaigns=None)
        sub.plan = deluxe
        self.assertTrue(sub.can_create_campaign())
