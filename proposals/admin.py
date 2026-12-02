"""
proposals/admin.py
"""
from django.contrib import admin
from .models import Proposal


@admin.register(Proposal)
class ProposalAdmin(admin.ModelAdmin):
    list_display = [
        "campaign", "promoter", "proposed_value",
        "status", "estimated_delivery_days", "created_at",
    ]
    list_filter = ["status"]
    search_fields = ["campaign__name", "promoter__user__full_name"]
    readonly_fields = ["created_at", "updated_at"]
