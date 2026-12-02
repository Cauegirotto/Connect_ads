"""
reviews/admin.py
"""
from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = [
        "review_type", "reviewer", "rating",
        "reviewed_promoter", "reviewed_company", "is_active", "created_at",
    ]
    list_filter = ["review_type", "rating", "is_active"]
    search_fields = ["reviewer__full_name", "reviewer__email"]
    readonly_fields = ["created_at", "updated_at"]
