"""
reviews/models.py — Avaliações entre empresas e divulgadores.
"""

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from core.models import TimeStampedModel


class Review(TimeStampedModel):
    """
    Avaliação mútua entre empresa e divulgador após conclusão de campanha.
    Uma proposta pode gerar no máximo duas avaliações:
    - empresa avalia divulgador
    - divulgador avalia empresa
    """

    class ReviewType(models.TextChoices):
        COMPANY_TO_PROMOTER = "company_to_promoter", "Empresa avalia Divulgador"
        PROMOTER_TO_COMPANY = "promoter_to_company", "Divulgador avalia Empresa"

    proposal = models.ForeignKey(
        "proposals.Proposal",
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name="Proposta",
    )
    reviewer = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="reviews_given",
        verbose_name="Autor da avaliação",
    )
    review_type = models.CharField(
        max_length=25,
        choices=ReviewType.choices,
        verbose_name="Tipo de avaliação",
    )

    # Avaliado (apenas um dos dois será preenchido)
    reviewed_promoter = models.ForeignKey(
        "promoters.PromoterProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviews_received",
        verbose_name="Divulgador avaliado",
    )
    reviewed_company = models.ForeignKey(
        "companies.CompanyProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviews_received",
        verbose_name="Empresa avaliada",
    )

    # Conteúdo
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Nota (1–5)",
    )
    comment = models.TextField(blank=True, verbose_name="Comentário")
    is_active = models.BooleanField(default=True, verbose_name="Ativa")

    class Meta:
        verbose_name = "Avaliação"
        verbose_name_plural = "Avaliações"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["proposal", "review_type"],
                name="unique_review_per_proposal_per_type",
            )
        ]

    def __str__(self):
        return (
            f"Avaliação {self.get_review_type_display()} "
            f"— Nota {self.rating}/5 | Proposta #{self.proposal_id}"
        )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Atualiza reputação do avaliado
        if self.reviewed_promoter:
            self.reviewed_promoter.update_reputation()
        if self.reviewed_company:
            self.reviewed_company.update_reputation()
