"""
companies/forms.py
"""
from django import forms
from .models import CompanyProfile

_BS = "form-control"
_BSS = "form-select"


class CompanyProfileForm(forms.ModelForm):
    class Meta:
        model = CompanyProfile
        fields = [
            "company_name", "cnpj", "website", "description", "logo",
            "segment", "size", "city", "state", "country",
            "phone", "contact_name",
        ]
        widgets = {
            "company_name": forms.TextInput(attrs={"class": _BS}),
            "cnpj": forms.TextInput(attrs={"class": _BS, "placeholder": "00.000.000/0001-00"}),
            "website": forms.URLInput(attrs={"class": _BS}),
            "description": forms.Textarea(attrs={"class": _BS, "rows": 4}),
            "logo": forms.FileInput(attrs={"class": "form-control"}),
            "segment": forms.TextInput(attrs={"class": _BS}),
            "size": forms.Select(attrs={"class": _BSS}),
            "city": forms.TextInput(attrs={"class": _BS}),
            "state": forms.TextInput(attrs={"class": _BS}),
            "country": forms.TextInput(attrs={"class": _BS}),
            "phone": forms.TextInput(attrs={"class": _BS}),
            "contact_name": forms.TextInput(attrs={"class": _BS}),
        }
