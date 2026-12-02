from django.contrib import admin
from .models import InfluencerInsight


@admin.register(InfluencerInsight)
class InfluencerInsightAdmin(admin.ModelAdmin):
    list_display = ["social_handle", "platform", "promoter", "status",
                    "declared_followers", "declared_engagement_rate",
                    "fake_followers_score", "engagement_is_consistent"]
    list_filter = ["status", "platform"]
    search_fields = ["social_handle", "promoter__user__full_name"]
    readonly_fields = ["created_at", "updated_at", "validated_at",
                       "fake_followers_score", "engagement_is_consistent",
                       "analysis_notes", "status"]
    actions = ["run_analysis"]

    @admin.action(description="🔍 Rodar análise automática")
    def run_analysis(self, request, queryset):
        for insight in queryset:
            insight.analyze()
        self.message_user(request, f"{queryset.count()} análises executadas.")
