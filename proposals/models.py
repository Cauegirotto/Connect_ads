"""
proposals/models.py — Propostas enviadas por divulgadores para campanhas.
"""

from django.db import models

from core.models import TimeStampedModel


class Proposal(TimeStampedModel):
    """
    Proposta de um divulgador para uma campanha.
    Constraint: um divulgador não pode enviar mais de uma proposta por campanha.
    """

    class Status(models.TextChoices):
        SENT = "sent", "Enviada"
        APPROVED = "approved", "Aprovada"
        REJECTED = "rejected", "Recusada"
        CANCELLED = "cancelled", "Cancelada"

    campaign = models.ForeignKey(
        "campaigns.Campaign",
        on_delete=models.CASCADE,
        related_name="proposals",
        verbose_name="Campanha",
    )
    promoter = models.ForeignKey(
        "promoters.PromoterProfile",
        on_delete=models.CASCADE,
        related_name="proposals",
        verbose_name="Divulgador",
    )

    # Conteúdo da proposta
    cover_letter = models.TextField(verbose_name="Carta de apresentação")
    proposed_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Valor proposto (R$)",
    )
    estimated_delivery_days = models.PositiveIntegerField(
        default=7,
        verbose_name="Prazo estimado (dias)",
    )
    approach = models.TextField(
        blank=True,
        verbose_name="Como pretende divulgar",
    )

    # Status e controle
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SENT,
        verbose_name="Status",
    )
    rejection_reason = models.TextField(
        blank=True,
        verbose_name="Motivo da recusa",
    )

    class Meta:
        verbose_name = "Proposta"
        verbose_name_plural = "Propostas"
        ordering = ["-created_at"]
        # Impede proposta duplicada do mesmo divulgador na mesma campanha
        constraints = [
            models.UniqueConstraint(
                fields=["campaign", "promoter"],
                name="unique_proposal_per_promoter_per_campaign",
            )
        ]

    def __str__(self):
        return (
            f"Proposta de {self.promoter.user.full_name} "
            f"→ {self.campaign.name} [{self.get_status_display()}]"
        )

    @property
    def is_approved(self):
        return self.status == self.Status.APPROVED

    @property
    def can_submit_delivery(self):
        """Só pode enviar entrega se aprovada e sem entrega em análise ou já aprovada."""
        if self.status != self.Status.APPROVED:
            return False
        return not self.deliveries.filter(
            status__in=["submitted", "under_review", "approved"]
        ).exists()

    def approve(self):
        self.status = self.Status.APPROVED
        self.save(update_fields=["status", "updated_at"])

    def reject(self, reason: str = ""):
        self.status = self.Status.REJECTED
        self.rejection_reason = reason
        self.save(update_fields=["status", "rejection_reason", "updated_at"])
