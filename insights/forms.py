"""
insights/forms.py
"""
from django import forms
from .models import InfluencerInsight

_BS = "form-control"
_BSS = "form-select"


class InfluencerInsightForm(forms.ModelForm):
    class Meta:
        model = InfluencerInsight
        fields = [
            "platform", "social_handle",
            "declared_followers", "declared_avg_likes",
            "declared_avg_views", "declared_engagement_rate",
            "screen_recording", "screenshot",
        ]
        widgets = {
            "platform": forms.Select(attrs={"class": _BSS}),
            "social_handle": forms.TextInput(attrs={
                "class": _BS, "placeholder": "@seuperfil"
            }),
            "declared_followers": forms.NumberInput(attrs={"class": _BS}),
            "declared_avg_likes": forms.NumberInput(attrs={"class": _BS}),
            "declared_avg_views": forms.NumberInput(attrs={"class": _BS}),
            "declared_engagement_rate": forms.NumberInput(attrs={
                "class": _BS, "step": "0.01"
            }),
            "screen_recording": forms.FileInput(attrs={"class": _BS}),
            "screenshot": forms.FileInput(attrs={"class": _BS}),
        }
        labels = {
            "social_handle": "@ do seu perfil (ex: @mariana.costa)",
            "declared_followers": "Quantos seguidores você tem?",
            "declared_avg_likes": "Média de curtidas por post",
            "declared_avg_views": "Média de visualizações (Reels/TikTok)",
            "declared_engagement_rate": "Taxa de engajamento (%)",
            "screen_recording": "Gravação de tela dos insights (MP4)",
            "screenshot": "Print dos insights",
        }

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get("screen_recording") and not cleaned.get("screenshot"):
            raise forms.ValidationError(
                "Envie a gravação de tela ou um print dos seus insights para validar."
            )
        return cleaned
