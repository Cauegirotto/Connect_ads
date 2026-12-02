"""
proposals/forms.py
"""
from django import forms
from .models import Proposal

_BS = "form-control"


class ProposalForm(forms.ModelForm):
    class Meta:
        model = Proposal
        fields = ["cover_letter", "proposed_value", "estimated_delivery_days", "approach"]
        widgets = {
            "cover_letter": forms.Textarea(attrs={"class": _BS, "rows": 5,
                "placeholder": "Apresente-se e explique por que é o melhor para esta campanha..."}),
            "proposed_value": forms.NumberInput(attrs={"class": _BS, "step": "0.01"}),
            "estimated_delivery_days": forms.NumberInput(attrs={"class": _BS, "min": "1"}),
            "approach": forms.Textarea(attrs={"class": _BS, "rows": 4,
                "placeholder": "Descreva como pretende realizar a divulgação..."}),
        }


class ProposalRejectionForm(forms.Form):
    reason = forms.CharField(
        widget=forms.Textarea(attrs={"class": _BS, "rows": 3,
            "placeholder": "Informe o motivo da recusa..."}),
        label="Motivo da recusa",
        required=False,
    )
