"""Filtro |brl: formata valores no padrão brasileiro (R$ 3.000,00)."""
from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()


@register.filter
def brl(value):
    if value in (None, ""):
        return "R$ 0,00"
    try:
        value = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return value
    s = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"
