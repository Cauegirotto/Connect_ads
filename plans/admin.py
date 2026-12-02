from django.contrib import admin
from .models import Plan, CompanySubscription


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ["name", "plan_type", "price", "max_campaigns",
                    "can_feature_campaigns", "access_verified_influencers"]
    list_filter = ["plan_type", "is_active"]


@admin.register(CompanySubscription)
class CompanySubscriptionAdmin(admin.ModelAdmin):
    list_display = ["company", "plan", "status", "campaigns_used_this_month",
                    "started_at", "expires_at"]
    list_filter = ["status", "plan"]
    search_fields = ["company__company_name"]
    readonly_fields = ["started_at", "created_at", "updated_at"]
