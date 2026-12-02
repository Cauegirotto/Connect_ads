"""
core/context_processors.py — Injeção de configurações globais nos templates.
"""

from django.conf import settings


def platform_settings(request):
    return {
        "PLATFORM_NAME": settings.PLATFORM_NAME,
        "PLATFORM_EMAIL": settings.PLATFORM_EMAIL,
        "PLATFORM_COMMISSION_RATE": settings.PLATFORM_COMMISSION_RATE,
    }
