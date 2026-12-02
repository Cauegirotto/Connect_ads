"""
notifications/models.py — Sistema de notificações internas da plataforma.
"""

from django.db import models

from core.models import TimeStampedModel


class Notification(TimeStampedModel):
    """
    Notificação interna enviada para um usuário.
    Pode ser gerada por signals ou services em qualquer parte do sistema.
    """

    class NotificationType(models.TextChoices):
        PROPOSAL_RECEIVED = "proposal_received", "Nova proposta recebida"
        PROPOSAL_APPROVED = "proposal_approved", "Proposta aprovada"
        PROPOSAL_REJECTED = "proposal_rejected", "Proposta recusada"
        DELIVERY_SUBMITTED = "delivery_submitted", "Entrega submetida"
        DELIVERY_APPROVED = "delivery_approved", "Entrega aprovada"
        DELIVERY_CHANGES = "delivery_changes", "Ajustes solicitados na entrega"
        PAYMENT_RELEASED = "payment_released", "Pagamento liberado"
        NEW_MESSAGE = "new_message", "Nova mensagem"
        CAMPAIGN_FEATURED = "campaign_featured", "Campanha destacada"
        PROFILE_VERIFIED = "profile_verified", "Perfil verificado"
        DISPUTE_OPENED = "dispute_opened", "Disputa aberta"
        SYSTEM = "system", "Mensagem do sistema"

    recipient = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="notifications",
        verbose_name="Destinatário",
    )
    notification_type = models.CharField(
        max_length=30,
        choices=NotificationType.choices,
        verbose_name="Tipo",
    )
    title = models.CharField(max_length=200, verbose_name="Título")
    message = models.TextField(verbose_name="Mensagem")
    url = models.CharField(max_length=500, blank=True, verbose_name="URL de ação")
    is_read = models.BooleanField(default=False, verbose_name="Lida")

    class Meta:
        verbose_name = "Notificação"
        verbose_name_plural = "Notificações"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_notification_type_display()}] → {self.recipient.full_name}"

    def mark_as_read(self):
        self.is_read = True
        self.save(update_fields=["is_read"])
