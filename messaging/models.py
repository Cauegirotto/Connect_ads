"""
messaging/models.py — Sistema simples de mensagens entre empresa e divulgador.
"""

from django.db import models

from core.models import TimeStampedModel


class Conversation(TimeStampedModel):
    """
    Conversa entre empresa e divulgador no contexto de uma proposta.
    """

    proposal = models.OneToOneField(
        "proposals.Proposal",
        on_delete=models.CASCADE,
        related_name="conversation",
        verbose_name="Proposta",
    )
    company_user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="company_conversations",
        verbose_name="Empresa",
    )
    promoter_user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="promoter_conversations",
        verbose_name="Divulgador",
    )
    is_active = models.BooleanField(default=True, verbose_name="Ativa")

    class Meta:
        verbose_name = "Conversa"
        verbose_name_plural = "Conversas"
        ordering = ["-updated_at"]

    def __str__(self):
        return (
            f"Conversa: {self.company_user.full_name} ↔ "
            f"{self.promoter_user.full_name} | {self.proposal.campaign.name}"
        )

    @property
    def last_message(self):
        return self.messages.order_by("-created_at").first()


class Message(TimeStampedModel):
    """
    Mensagem individual dentro de uma conversa.
    """

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
        verbose_name="Conversa",
    )
    sender = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="sent_messages",
        verbose_name="Remetente",
    )
    content = models.TextField(verbose_name="Conteúdo")
    attachment = models.FileField(
        upload_to="messages/attachments/",
        null=True,
        blank=True,
        verbose_name="Anexo",
    )
    is_read = models.BooleanField(default=False, verbose_name="Lida")

    class Meta:
        verbose_name = "Mensagem"
        verbose_name_plural = "Mensagens"
        ordering = ["created_at"]

    def __str__(self):
        return f"Msg de {self.sender.full_name} — {self.created_at:%d/%m/%Y %H:%M}"


class Dispute(TimeStampedModel):
    """
    Disputa aberta quando empresa e divulgador não chegam a acordo.
    O admin resolve a disputa.
    """

    class Status(models.TextChoices):
        OPEN = "open", "Aberta"
        UNDER_REVIEW = "under_review", "Em análise pelo admin"
        RESOLVED_COMPANY = "resolved_company", "Resolvida a favor da empresa"
        RESOLVED_PROMOTER = "resolved_promoter", "Resolvida a favor do divulgador"
        CANCELLED = "cancelled", "Cancelada"

    proposal = models.OneToOneField(
        "proposals.Proposal",
        on_delete=models.CASCADE,
        related_name="dispute",
        verbose_name="Proposta",
    )
    opened_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="disputes_opened",
        verbose_name="Aberta por",
    )
    reason = models.TextField(verbose_name="Motivo da disputa")
    evidence = models.FileField(
        upload_to="disputes/evidence/",
        null=True,
        blank=True,
        verbose_name="Evidência",
    )
    status = models.CharField(
        max_length=25,
        choices=Status.choices,
        default=Status.OPEN,
        verbose_name="Status",
    )
    admin_notes = models.TextField(blank=True, verbose_name="Notas do admin")
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name="Resolvida em")
    resolved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="disputes_resolved",
        verbose_name="Resolvida por",
    )

    class Meta:
        verbose_name = "Disputa"
        verbose_name_plural = "Disputas"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Disputa #{self.pk} — {self.proposal.campaign.name} [{self.get_status_display()}]"
