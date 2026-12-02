"""
messaging/forms.py
"""
from django import forms
from .models import Message

_BS = "form-control"


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["content", "attachment"]
        widgets = {
            "content": forms.Textarea(attrs={"class": _BS, "rows": 3,
                "placeholder": "Escreva sua mensagem...", "id": "messageInput"}),
            "attachment": forms.FileInput(attrs={"class": _BS}),
        }
