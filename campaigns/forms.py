"""
campaigns/forms.py
"""
from django import forms
from .models import Campaign

_BS = "form-control"
_BSS = "form-select"


class CampaignForm(forms.ModelForm):
    class Meta:
        model = Campaign
        fields = [
            "name", "product_service", "description", "objective",
            "rules", "product_link", "category", "promoter_type",
            "budget", "budget_per_promoter", "promoters_needed",
            "start_date", "end_date", "support_material",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": _BS}),
            "product_service": forms.TextInput(attrs={"class": _BS}),
            "description": forms.Textarea(attrs={"class": _BS, "rows": 4}),
            "objective": forms.Textarea(attrs={"class": _BS, "rows": 3}),
            "rules": forms.Textarea(attrs={"class": _BS, "rows": 3}),
            "product_link": forms.URLInput(attrs={"class": _BS}),
            "category": forms.Select(attrs={"class": _BSS}),
            "promoter_type": forms.Select(attrs={"class": _BSS}),
            "budget": forms.NumberInput(attrs={"class": _BS, "step": "0.01"}),
            "budget_per_promoter": forms.NumberInput(attrs={"class": _BS, "step": "0.01"}),
            "promoters_needed": forms.NumberInput(attrs={"class": _BS, "min": "1"}),
            "start_date": forms.DateInput(attrs={"class": _BS, "type": "date"}),
            "end_date": forms.DateInput(attrs={"class": _BS, "type": "date"}),
            "support_material": forms.FileInput(attrs={"class": _BS}),
        }

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_date")
        end = cleaned.get("end_date")
        if start and end and end <= start:
            raise forms.ValidationError("A data de encerramento deve ser posterior à de início.")
        return cleaned
