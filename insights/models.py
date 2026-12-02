"""
insights/models.py — Validação de influenciadores.
"""
from django.db import models
from core.models import TimeStampedModel


class InfluencerInsight(TimeStampedModel):

    class Status(models.TextChoices):
        PENDING = "pending", "Pendente de análise"
        APPROVED = "approved", "Aprovado"
        REJECTED = "rejected", "Reprovado"
        SUSPICIOUS = "suspicious", "Suspeito"

    class Platform(models.TextChoices):
        INSTAGRAM = "instagram", "Instagram"
        TIKTOK = "tiktok", "TikTok"
        YOUTUBE = "youtube", "YouTube"
        OTHER = "other", "Outra"

    promoter = models.ForeignKey(
        "promoters.PromoterProfile",
        on_delete=models.CASCADE,
        related_name="insights",
        verbose_name="Divulgador"
    )
    platform = models.CharField(
        max_length=20, choices=Platform.choices,
        verbose_name="Plataforma"
    )
    # @ do perfil
    social_handle = models.CharField(
        max_length=100, verbose_name="@ do perfil"
    )
    # Dados declarados pelo influenciador
    declared_followers = models.PositiveIntegerField(
        verbose_name="Seguidores declarados"
    )
    declared_avg_likes = models.PositiveIntegerField(
        verbose_name="Média de curtidas declarada"
    )
    declared_avg_views = models.PositiveIntegerField(
        null=True, blank=True,
        verbose_name="Média de visualizações declarada"
    )
    declared_engagement_rate = models.DecimalField(
        max_digits=5, decimal_places=2,
        verbose_name="Taxa de engajamento declarada (%)"
    )
    # Evidência enviada (gravação de tela)
    screen_recording = models.FileField(
        upload_to="insights/recordings/",
        null=True, blank=True,
        verbose_name="Gravação de tela dos insights"
    )
    screenshot = models.ImageField(
        upload_to="insights/screenshots/",
        null=True, blank=True,
        verbose_name="Print dos insights"
    )
    # Análise automática
    status = models.CharField(
        max_length=20, choices=Status.choices,
        default=Status.PENDING, verbose_name="Status"
    )
    fake_followers_score = models.DecimalField(
        max_digits=5, decimal_places=2,
        null=True, blank=True,
        verbose_name="Score de seguidores falsos (%)"
    )
    engagement_is_consistent = models.BooleanField(
        null=True, blank=True,
        verbose_name="Engajamento consistente com seguidores"
    )
    analysis_notes = models.TextField(
        blank=True, verbose_name="Notas da análise"
    )
    validated_at = models.DateTimeField(
        null=True, blank=True, verbose_name="Validado em"
    )

    class Meta:
        verbose_name = "Insight de Influenciador"
        verbose_name_plural = "Insights de Influenciadores"
        ordering = ["-created_at"]
        unique_together = ["promoter", "platform"]

    def __str__(self):
        return f"{self.social_handle} ({self.get_platform_display()}) — {self.get_status_display()}"

    def analyze(self):
        """
        Análise automática baseada nos números DECLARADOS + evidência enviada.
        Regras (heurísticas, não substituem revisão do admin):
          1. Curtidas/seguidores muito baixo (<0,5%) ou muito alto (>20%) = suspeito
          2. Taxa de engajamento declarada difere >5 p.p. da calculada = suspeito
          3. Seguidores do insight diferem >10% do cadastro do perfil = suspeito
          4. Views/seguidores absurdo (>10x) = suspeito
        """
        from decimal import Decimal
        from django.utils import timezone

        notes, suspicious = [], False
        followers = self.declared_followers

        if followers > 0:
            engagement = (self.declared_avg_likes / followers) * 100

            if engagement < 0.5:
                notes.append(f"Engajamento muito baixo ({engagement:.2f}%): possível base de seguidores inativos/comprados.")
                suspicious = True
            elif engagement > 20:
                notes.append(f"Engajamento anormalmente alto ({engagement:.2f}%): possível compra de curtidas.")
                suspicious = True
            else:
                notes.append(f"Engajamento calculado dentro do esperado ({engagement:.2f}%).")

            if abs(float(self.declared_engagement_rate) - engagement) > 5:
                notes.append(
                    f"Taxa declarada ({self.declared_engagement_rate}%) não bate com a calculada ({engagement:.2f}%)."
                )
                suspicious = True

            if self.declared_avg_views and self.declared_avg_views > followers * 10:
                notes.append("Média de visualizações incompatível com o número de seguidores.")
                suspicious = True

            if engagement < 1:
                score = 70
            elif engagement < 2:
                score = 30
            else:
                score = 10
            self.fake_followers_score = Decimal(score)

        # Consistência com o cadastro do perfil
        profile_followers = self.promoter.followers_count
        if profile_followers:
            diff = abs(profile_followers - followers) / max(profile_followers, 1)
            if diff > 0.10:
                notes.append(
                    f"Seguidores do insight ({followers}) divergem do cadastro do perfil ({profile_followers})."
                )
                suspicious = True
            else:
                notes.append("Seguidores batem com o cadastro do perfil.")

        if not (self.screen_recording or self.screenshot):
            notes.append("Sem evidência anexada (gravação ou print).")
            suspicious = True

        self.engagement_is_consistent = not suspicious
        self.analysis_notes = " | ".join(notes)
        self.validated_at = timezone.now()

        if suspicious:
            self.status = self.Status.SUSPICIOUS
        else:
            self.status = self.Status.APPROVED
            self.promoter.is_verified = True
            self.promoter.save(update_fields=["is_verified"])

        self.save()
        return self.status
