"""
promoters/forms.py
"""
from django import forms
from .models import PromoterProfile

_BS = "form-control"
_BSS = "form-select"


class PromoterProfileForm(forms.ModelForm):
    class Meta:
        model = PromoterProfile
        fields = [
            "promoter_type", "bio", "city", "state", "country",
            "niche", "categories", "average_price",
            "portfolio_url", "portfolio_description",
            "instagram", "youtube", "tiktok", "facebook", "linkedin",
            "twitter", "other_social",
            "followers_count", "engagement_rate", "main_platform",
            "specialties", "managed_budget",
        ]
        widgets = {
            "promoter_type": forms.Select(attrs={"class": _BSS}),
            "bio": forms.Textarea(attrs={"class": _BS, "rows": 4}),
            "city": forms.TextInput(attrs={"class": _BS}),
            "state": forms.TextInput(attrs={"class": _BS}),
            "country": forms.TextInput(attrs={"class": _BS}),
            "niche": forms.TextInput(attrs={"class": _BS}),
            "categories": forms.CheckboxSelectMultiple(),
            "average_price": forms.NumberInput(attrs={"class": _BS, "step": "0.01"}),
            "portfolio_url": forms.URLInput(attrs={"class": _BS}),
            "portfolio_description": forms.Textarea(attrs={"class": _BS, "rows": 3}),
            "instagram": forms.URLInput(attrs={"class": _BS}),
            "youtube": forms.URLInput(attrs={"class": _BS}),
            "tiktok": forms.URLInput(attrs={"class": _BS}),
            "facebook": forms.URLInput(attrs={"class": _BS}),
            "linkedin": forms.URLInput(attrs={"class": _BS}),
            "twitter": forms.URLInput(attrs={"class": _BS}),
            "other_social": forms.URLInput(attrs={"class": _BS}),
            "followers_count": forms.NumberInput(attrs={"class": _BS}),
            "engagement_rate": forms.NumberInput(attrs={"class": _BS, "step": "0.01"}),
            "main_platform": forms.TextInput(attrs={"class": _BS}),
            "specialties": forms.Textarea(attrs={"class": _BS, "rows": 3,
                "placeholder": "Ex: Facebook Ads, Google Ads, TikTok Ads"}),
            "managed_budget": forms.NumberInput(attrs={"class": _BS, "step": "0.01"}),
        }
