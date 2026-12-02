"""
companies/models.py — Perfil e dados da empresa anunciante.
"""

from decimal import Decimal

from django.db import models

from core.models import TimeStampedModel


class CompanyProfile(TimeStampedModel):
    """
    Perfil completo da empresa anunciante.
    Relacionamento 1:1 com User (role=company).
    """

    class CompanySize(models.TextChoices):
        MICRO = "micro", "Microempresa (até 9 funcionários)"
        SMALL = "small", "Pequena (10–49 funcionários)"
        MEDIUM = "medium", "Média (50–249 funcionários)"
        LARGE = "large", "Grande (250+ funcionários)"

    user = models.OneToOneField(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="company_profile",
        verbose_name="Usuário",
    )

    # Dados básicos
    company_name = models.CharField(max_length=200, verbose_name="Nome da empresa")
    cnpj = models.CharField(max_length=20, blank=True, verbose_name="CNPJ")
    website = models.URLField(blank=True, verbose_name="Site")
    description = models.TextField(blank=True, verbose_name="Descrição")
    logo = models.ImageField(
        upload_to="companies/logos/",
        null=True,
        blank=True,
        verbose_name="Logo",
    )

    # Segmento
    segment = models.CharField(max_length=100, blank=True, verbose_name="Segmento")
    size = models.CharField(
        max_length=20,
        choices=CompanySize.choices,
        blank=True,
        verbose_name="Porte",
    )

    # Localização
    city = models.CharField(max_length=100, blank=True, verbose_name="Cidade")
    state = models.CharField(max_length=50, blank=True, verbose_name="Estado")
    country = models.CharField(max_length=50, default="Brasil", verbose_name="País")

    # Contato
    phone = models.CharField(max_length=20, blank=True, verbose_name="Telefone")
    contact_name = models.CharField(max_length=150, blank=True, verbose_name="Nome do contato")

    # Status
    is_verified = models.BooleanField(default=False, verbose_name="Empresa verificada")
    is_active = models.BooleanField(default=True, verbose_name="Ativa")

    # Reputação (calculada via signals/services)
    average_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Média de avaliações",
    )
    total_campaigns = models.PositiveIntegerField(default=0, verbose_name="Total de campanhas")

    class Meta:
        verbose_name = "Perfil de Empresa"
        verbose_name_plural = "Perfis de Empresas"
        ordering = ["-created_at"]

    def __str__(self):
        return self.company_name

    def update_reputation(self):
        """Recalcula média de avaliações recebidas pela empresa."""
        from reviews.models import Review
        reviews = Review.objects.filter(reviewed_company=self, is_active=True)
        if reviews.exists():
            total = sum(r.rating for r in reviews)
            self.average_rating = round(total / reviews.count(), 2)
        else:
            self.average_rating = 0.00
        self.save(update_fields=["average_rating"])
