"""
promoters/models.py — Perfil do divulgador (gestor de tráfego, micro influenciador, macro influenciador).
"""
from decimal import Decimal

from django.db import models
from core.models import TimeStampedModel


class PromoterProfile(TimeStampedModel):

    class PromoterType(models.TextChoices):
        TRAFFIC_MANAGER = "traffic_manager", "Gestor de Tráfego"
        MICRO_INFLUENCER = "micro_influencer", "Micro Influenciador"
        MACRO_INFLUENCER = "macro_influencer", "Macro Influenciador"

    user = models.OneToOneField(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="promoter_profile",
        verbose_name="Usuário",
    )
    promoter_type = models.CharField(
        max_length=20,
        choices=PromoterType.choices,
        verbose_name="Tipo de divulgador",
    )

    # Dados básicos
    bio = models.TextField(blank=True, verbose_name="Bio / Apresentação")
    city = models.CharField(max_length=100, blank=True, verbose_name="Cidade")
    state = models.CharField(max_length=50, blank=True, verbose_name="Estado")
    country = models.CharField(max_length=50, default="Brasil", verbose_name="País")

    # Nicho e categoria
    niche = models.CharField(max_length=100, blank=True, verbose_name="Nicho principal")
    categories = models.ManyToManyField(
        "campaigns.CampaignCategory",
        blank=True,
        related_name="promoters",
        verbose_name="Categorias de interesse",
    )

    # Financeiro
    average_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"),
        verbose_name="Valor médio cobrado (R$)",
    )

    # Portfólio
    portfolio_url = models.URLField(blank=True, verbose_name="URL do portfólio")
    portfolio_description = models.TextField(blank=True, verbose_name="Descrição do portfólio")

    # Redes sociais
    instagram = models.URLField(blank=True, verbose_name="Instagram")
    youtube = models.URLField(blank=True, verbose_name="YouTube")
    tiktok = models.URLField(blank=True, verbose_name="TikTok")
    facebook = models.URLField(blank=True, verbose_name="Facebook")
    linkedin = models.URLField(blank=True, verbose_name="LinkedIn")
    twitter = models.URLField(blank=True, verbose_name="Twitter / X")
    other_social = models.URLField(blank=True, verbose_name="Outra rede social")

    # Métricas de influenciador
    followers_count = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="Número de seguidores"
    )
    engagement_rate = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        verbose_name="Taxa de engajamento (%)",
    )
    main_platform = models.CharField(
        max_length=50, blank=True,
        verbose_name="Principal plataforma",
    )

    # Campos específicos para gestor de tráfego
    specialties = models.TextField(
        blank=True, verbose_name="Especialidades",
        help_text="Ex: Facebook Ads, Google Ads, TikTok Ads",
    )
    managed_budget = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True,
        verbose_name="Budget mensal médio gerenciado (R$)",
    )

    # Status
    is_verified = models.BooleanField(default=False, verbose_name="Divulgador verificado")
    is_active = models.BooleanField(default=True, verbose_name="Ativo")
    is_featured = models.BooleanField(default=False, verbose_name="Em destaque")

    # Reputação
    average_rating = models.DecimalField(
        max_digits=3, decimal_places=2, default=Decimal("0.00"),
        verbose_name="Média de avaliações",
    )
    total_deliveries_approved = models.PositiveIntegerField(
        default=0, verbose_name="Total de entregas aprovadas"
    )
    total_campaigns_completed = models.PositiveIntegerField(
        default=0, verbose_name="Campanhas concluídas"
    )
    delivery_approval_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("0.00"),
        verbose_name="Taxa de aprovação de entregas (%)",
    )

    class Meta:
        verbose_name = "Perfil de Divulgador"
        verbose_name_plural = "Perfis de Divulgadores"
        ordering = ["-average_rating", "-created_at"]

    def __str__(self):
        return f"{self.user.full_name} ({self.get_promoter_type_display()})"

    @property
    def follower_badge(self):
        """Retorna o badge baseado no número de seguidores."""
        if not self.followers_count:
            return ""
        if self.followers_count < 10000:
            return "🌱 Nano"
        elif self.followers_count < 100000:
            return "⭐ Micro"
        else:
            return "🚀 Macro"

    def update_reputation(self):
        from reviews.models import Review
        from deliveries.models import Delivery
        reviews = Review.objects.filter(reviewed_promoter=self, is_active=True)
        if reviews.exists():
            total = sum(r.rating for r in reviews)
            self.average_rating = round(total / reviews.count(), 2)
        else:
            self.average_rating = 0.00
        all_deliveries = Delivery.objects.filter(proposal__promoter=self)
        approved = all_deliveries.filter(status=Delivery.Status.APPROVED)
        total_count = all_deliveries.count()
        if total_count > 0:
            self.delivery_approval_rate = round((approved.count() / total_count) * 100, 2)
            self.total_deliveries_approved = approved.count()
        else:
            self.delivery_approval_rate = 0.00
            self.total_deliveries_approved = 0
        self.save(update_fields=[
            "average_rating", "delivery_approval_rate", "total_deliveries_approved",
        ])
