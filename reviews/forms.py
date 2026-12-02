"""
reviews/forms.py
"""
from django import forms
from .models import Review

_BS = "form-control"


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {
            "rating": forms.Select(
                choices=[(i, f"{i} estrela{'s' if i > 1 else ''}") for i in range(1, 6)],
                attrs={"class": "form-select"},
            ),
            "comment": forms.Textarea(attrs={"class": _BS, "rows": 3,
                "placeholder": "Deixe um comentário (opcional)..."}),
        }
