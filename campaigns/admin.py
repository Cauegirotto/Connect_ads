"""
campaigns/admin.py
"""
from django.contrib import admin
from .models import Campaign, CampaignCategory


@admin.register(CampaignCategory)
class CampaignCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "is_active"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name"]


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = [
        "name", "company", "promoter_type", "status",
        "budget", "promoters_needed", "is_featured",
        "start_date", "end_date",
    ]
    list_filter = ["status", "promoter_type", "is_featured", "category"]
    search_fields = ["name", "product_service", "company__company_name"]
    readonly_fields = ["created_at", "updated_at"]
    actions = ["feature_campaigns", "unfeature_campaigns", "open_campaigns", "cancel_campaigns"]

    @admin.action(description="⭐ Destacar campanhas")
    def feature_campaigns(self, request, queryset):
        queryset.update(is_featured=True)

    @admin.action(description="Remove destaque das campanhas")
    def unfeature_campaigns(self, request, queryset):
        queryset.update(is_featured=False)

    @admin.action(description="🟢 Abrir campanhas")
    def open_campaigns(self, request, queryset):
        queryset.update(status=Campaign.Status.OPEN)

    @admin.action(description="🔴 Cancelar campanhas")
    def cancel_campaigns(self, request, queryset):
        queryset.update(status=Campaign.Status.CANCELLED)
