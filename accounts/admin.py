"""
accounts/admin.py — Admin para usuários da plataforma.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ["-created_at"]
    list_display = [
        "email", "full_name", "role", "is_verified",
        "is_active", "is_staff", "created_at",
    ]
    list_filter = ["role", "is_active", "is_verified", "is_staff"]
    search_fields = ["email", "full_name"]
    readonly_fields = ["created_at", "updated_at", "last_login"]

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Dados pessoais"), {"fields": ("full_name", "avatar")}),
        (_("Papel na plataforma"), {"fields": ("role", "is_verified")}),
        (_("Permissões"), {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        (_("Datas"), {"fields": ("last_login", "created_at", "updated_at")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "full_name", "role", "password1", "password2"),
        }),
    )

    actions = ["mark_verified", "mark_unverified", "deactivate_users"]

    @admin.action(description="✅ Marcar como verificado")
    def mark_verified(self, request, queryset):
        queryset.update(is_verified=True)

    @admin.action(description="❌ Remover verificação")
    def mark_unverified(self, request, queryset):
        queryset.update(is_verified=False)

    @admin.action(description="🚫 Desativar usuários selecionados")
    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)
