"""
core/models.py — Modelo base com timestamps para todos os apps.
"""

from django.db import models


class TimeStampedModel(models.Model):
    """Modelo abstrato com created_at e updated_at."""

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        abstract = True
