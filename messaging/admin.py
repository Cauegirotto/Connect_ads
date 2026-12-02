"""
messaging/admin.py
"""
from django.contrib import admin
from .models import Conversation, Message, Dispute


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ["proposal", "company_user", "promoter_user", "is_active", "updated_at"]
    search_fields = ["company_user__full_name", "promoter_user__full_name"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ["sender", "conversation", "is_read", "created_at"]
    list_filter = ["is_read"]
    search_fields = ["sender__full_name", "content"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(Dispute)
class DisputeAdmin(admin.ModelAdmin):
    list_display = [
        "proposal", "opened_by", "status", "resolved_by", "resolved_at",
    ]
    list_filter = ["status"]
    search_fields = ["proposal__campaign__name", "opened_by__full_name"]
    readonly_fields = ["created_at", "updated_at", "resolved_at"]
