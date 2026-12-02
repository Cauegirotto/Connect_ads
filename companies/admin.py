"""
companies/admin.py
"""
from django.contrib import admin
from .models import CompanyProfile


@admin.register(CompanyProfile)
class CompanyProfileAdmin(admin.ModelAdmin):
    list_display = [
        "company_name", "user", "segment", "city", "state",
        "is_verified", "is_active", "average_rating", "total_campaigns",
    ]
    list_filter = ["is_verified", "is_active", "size", "country"]
    search_fields = ["company_name", "cnpj", "user__email"]
    readonly_fields = ["created_at", "updated_at", "average_rating", "total_campaigns"]
    actions = ["verify_companies", "unverify_companies"]

    @admin.action(description="✅ Verificar empresas selecionadas")
    def verify_companies(self, request, queryset):
        queryset.update(is_verified=True)

    @admin.action(description="❌ Remover verificação das empresas")
    def unverify_companies(self, request, queryset):
        queryset.update(is_verified=False)
