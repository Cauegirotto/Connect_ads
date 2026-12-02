"""
deliveries/signals.py — efeitos disparados só nas TRANSIÇÕES de status.
"""
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import Delivery


@receiver(pre_save, sender=Delivery)
def remember_old_status(sender, instance, **kwargs):
    instance._old_status = None
    if instance.pk:
        instance._old_status = (
            Delivery.objects.filter(pk=instance.pk).values_list("status", flat=True).first()
        )


@receiver(post_save, sender=Delivery)
def on_delivery_saved(sender, instance, created, **kwargs):
    from payments.models import Payment
    from payments.services import NotificationService, PaymentService, ReputationService

    changed = created or instance._old_status != instance.status

    if not changed:
        return

    if instance.status == Delivery.Status.SUBMITTED:
        NotificationService.send_delivery_submitted(instance)

    elif instance.status == Delivery.Status.APPROVED:
        NotificationService.send_delivery_approved(instance)
        payment = Payment.objects.filter(proposal=instance.proposal).first()
        if payment and payment.status == Payment.Status.HELD:
            PaymentService.release_payment(payment)
        promoter = instance.proposal.promoter
        ReputationService.increment_campaigns_completed(promoter)
        ReputationService.update_promoter(promoter)

    elif instance.status == Delivery.Status.REJECTED:
        payment = Payment.objects.filter(proposal=instance.proposal).first()
        if payment and payment.status == Payment.Status.HELD:
            PaymentService.refund_payment(payment, "Entrega recusada pela empresa")
