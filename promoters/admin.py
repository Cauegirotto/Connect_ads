"""
promoters/admin.py
"""
from django.contrib import admin
from .models import PromoterProfile


@admin.register(PromoterProfile)
class PromoterProfileAdmin(admin.ModelAdmin):
    list_display = [
        "user", "promoter_type", "niche", "city",
        "is_verified", "is_featured", "average_rating",
        "total_campaigns_completed", "delivery_approval_rate",
    ]
    list_filter = ["promoter_type", "is_verified", "is_featured", "is_active", "country"]
    search_fields = ["user__full_name", "user__email", "niche"]
    readonly_fields = [
        "created_at", "updated_at", "average_rating",
        "total_deliveries_approved", "total_campaigns_completed", "delivery_approval_rate",
    ]
    actions = ["verify_promoters", "unverify_promoters", "feature_promoters"]

    @admin.action(description="✅ Verificar divulgadores selecionados")
    def verify_promoters(self, request, queryset):
        queryset.update(is_verified=True)

    @admin.action(description="❌ Remover verificação dos divulgadores")
    def unverify_promoters(self, request, queryset):
        queryset.update(is_verified=False)

    @admin.action(description="⭐ Destacar divulgadores")
    def feature_promoters(self, request, queryset):
        queryset.update(is_featured=True)
