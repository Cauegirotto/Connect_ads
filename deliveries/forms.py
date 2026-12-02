"""
deliveries/forms.py
"""
from django import forms
from .models import Delivery

_BS = "form-control"


class DeliveryForm(forms.ModelForm):
    class Meta:
        model = Delivery
        fields = ["title", "description", "delivery_link", "attachment", "screenshots"]
        widgets = {
            "title": forms.TextInput(attrs={"class": _BS,
                "placeholder": "Título descritivo da entrega"}),
            "description": forms.Textarea(attrs={"class": _BS, "rows": 4,
                "placeholder": "Descreva o que foi feito e como foi realizada a divulgação..."}),
            "delivery_link": forms.URLInput(attrs={"class": _BS,
                "placeholder": "https://..."}),
            "attachment": forms.FileInput(attrs={"class": _BS}),
            "screenshots": forms.FileInput(attrs={"class": _BS}),
        }


class DeliveryFeedbackForm(forms.Form):
    feedback = forms.CharField(
        widget=forms.Textarea(attrs={"class": _BS, "rows": 3}),
        label="Feedback",
        required=False,
    )
