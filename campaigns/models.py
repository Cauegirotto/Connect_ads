"""
campaigns/models.py
"""
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from core.models import TimeStampedModel


class CampaignCategory(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nome")
    slug = models.SlugField(max_length=120, unique=True, verbose_name="Slug")
    icon = models.CharField(max_length=50, blank=True, verbose_name="Ícone (CSS class)")
    is_active = models.BooleanField(default=True, verbose_name="Ativa")

    class Meta:
        verbose_name = "Categoria de Campanha"
        verbose_name_plural = "Categorias de Campanhas"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Campaign(TimeStampedModel):

    class Status(models.TextChoices):
        DRAFT = "draft", "Rascunho"
        OPEN = "open", "Aberta"
        IN_PROGRESS = "in_progress", "Em andamento"
        COMPLETED = "completed", "Concluída"
        CANCELLED = "cancelled", "Cancelada"

    class PromoterType(models.TextChoices):
        TRAFFIC_MANAGER = "traffic_manager", "Gestor de Tráfego"
        MICRO_INFLUENCER = "micro_influencer", "Micro Influenciador"
        MACRO_INFLUENCER = "macro_influencer", "Macro Influenciador"
        ANY = "any", "Qualquer tipo"

    company = models.ForeignKey(
        "companies.CompanyProfile",
        on_delete=models.CASCADE,
        related_name="campaigns",
        verbose_name="Empresa",
    )
    name = models.CharField(max_length=200, verbose_name="Nome da campanha")
    product_service = models.CharField(max_length=200, verbose_name="Produto ou serviço")
    description = models.TextField(verbose_name="Descrição")
    objective = models.TextField(verbose_name="Objetivo da campanha")
    rules = models.TextField(blank=True, verbose_name="Regras da campanha")
    product_link = models.URLField(blank=True, verbose_name="Link do produto/serviço")
    category = models.ForeignKey(
        CampaignCategory, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="campaigns", verbose_name="Categoria",
    )
    promoter_type = models.CharField(
        max_length=20, choices=PromoterType.choices,
        default=PromoterType.ANY, verbose_name="Tipo de divulgador desejado",
    )
    budget = models.DecimalField(
        max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0.01)], verbose_name="Orçamento total (R$)",
    )
    budget_per_promoter = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0.01)], verbose_name="Valor por divulgador (R$)",
    )
    promoters_needed = models.PositiveIntegerField(
        default=1, verbose_name="Quantidade de divulgadores desejados"
    )
    start_date = models.DateField(verbose_name="Data de início")
    end_date = models.DateField(verbose_name="Data de encerramento")
    status = models.CharField(
        max_length=20, choices=Status.choices,
        default=Status.DRAFT, verbose_name="Status",
    )
    is_featured = models.BooleanField(default=False, verbose_name="Em destaque")
    support_material = models.FileField(
        upload_to="campaigns/materials/", null=True, blank=True,
        verbose_name="Material de apoio",
    )

    class Meta:
        verbose_name = "Campanha"
        verbose_name_plural = "Campanhas"
        ordering = ["-is_featured", "-created_at"]

    def __str__(self):
        return f"{self.name} — {self.company.company_name}"

    def calculate_commission(self):
        rate = settings.PLATFORM_COMMISSION_RATE
        return round(self.budget * rate, 2)

    @property
    def approved_proposals_count(self):
        return self.proposals.filter(status="approved").count()

    @property
    def is_open(self):
        return self.status == self.Status.OPEN

    @property
    def slots_available(self):
        return self.promoters_needed - self.approved_proposals_count
