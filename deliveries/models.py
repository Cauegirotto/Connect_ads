"""
deliveries/models.py — Entregas realizadas pelos divulgadores em campanhas aprovadas.
"""

from django.db import models

from core.models import TimeStampedModel


class Delivery(TimeStampedModel):
    """
    Entrega associada a uma proposta aprovada.
    O divulgador envia evidências (links, prints, arquivos) para aprovação da empresa.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pendente"
        SUBMITTED = "submitted", "Submetida"
        UNDER_REVIEW = "under_review", "Em análise"
        APPROVED = "approved", "Aprovada"
        CHANGES_REQUESTED = "changes_requested", "Ajustes solicitados"
        REJECTED = "rejected", "Rejeitada"

    proposal = models.ForeignKey(
        "proposals.Proposal",
        on_delete=models.CASCADE,
        related_name="deliveries",
        verbose_name="Proposta",
    )

    # Conteúdo da entrega
    title = models.CharField(max_length=200, verbose_name="Título da entrega")
    description = models.TextField(verbose_name="Descrição do que foi feito")
    delivery_link = models.URLField(blank=True, verbose_name="Link da divulgação")
    attachment = models.FileField(
        upload_to="deliveries/attachments/",
        null=True,
        blank=True,
        verbose_name="Arquivo/print de evidência",
    )
    screenshots = models.ImageField(
        upload_to="deliveries/screenshots/",
        null=True,
        blank=True,
        verbose_name="Screenshot de evidência",
    )

    # Status
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Status",
    )

    # Feedback da empresa
    feedback = models.TextField(blank=True, verbose_name="Feedback da empresa")
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name="Aprovado em")

    class Meta:
        verbose_name = "Entrega"
        verbose_name_plural = "Entregas"
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"Entrega: {self.title} "
            f"| {self.proposal.promoter.user.full_name} "
            f"[{self.get_status_display()}]"
        )

    @property
    def is_approved(self):
        return self.status == self.Status.APPROVED

    def approve(self):
        from django.utils import timezone
        self.status = self.Status.APPROVED
        self.approved_at = timezone.now()
        self.save(update_fields=["status", "approved_at", "updated_at"])

    def request_changes(self, feedback: str):
        self.status = self.Status.CHANGES_REQUESTED
        self.feedback = feedback
        self.save(update_fields=["status", "feedback", "updated_at"])
