"""
deliveries/admin.py
"""
from django.contrib import admin
from .models import Delivery


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = [
        "title", "proposal", "status", "approved_at", "created_at",
    ]
    list_filter = ["status"]
    search_fields = ["title", "proposal__campaign__name", "proposal__promoter__user__full_name"]
    readonly_fields = ["created_at", "updated_at", "approved_at"]
