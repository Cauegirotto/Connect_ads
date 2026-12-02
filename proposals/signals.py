"""
proposals/signals.py — efeitos colaterais disparados só nas TRANSIÇÕES de status.
"""
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import Proposal


@receiver(pre_save, sender=Proposal)
def remember_old_status(sender, instance, **kwargs):
    instance._old_status = None
    if instance.pk:
        instance._old_status = (
            Proposal.objects.filter(pk=instance.pk).values_list("status", flat=True).first()
        )


@receiver(post_save, sender=Proposal)
def on_proposal_saved(sender, instance, created, **kwargs):
    from payments.services import NotificationService, PaymentService

    if created:
        NotificationService.send_proposal_received(instance)
        return

    if instance.status == Proposal.Status.APPROVED and instance._old_status != Proposal.Status.APPROVED:
        PaymentService.create_payment(instance)      # retém valor + taxa da empresa
        NotificationService.send_proposal_approved(instance)
