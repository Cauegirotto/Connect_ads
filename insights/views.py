"""
insights/views.py
"""
from django.contrib import messages
from django.shortcuts import redirect, render, get_object_or_404

from core.decorators import promoter_required
from .models import InfluencerInsight
from .forms import InfluencerInsightForm


@promoter_required
def submit_insight(request):
    promoter = request.user.promoter_profile
    if request.method == "POST":
        form = InfluencerInsightForm(request.POST, request.FILES)
        if form.is_valid():
            data = form.cleaned_data
            insight, _ = InfluencerInsight.objects.update_or_create(
                promoter=promoter,
                platform=data["platform"],
                defaults={k: v for k, v in data.items() if k != "platform"},
            )
            # Roda análise automática
            status = insight.analyze()
            if status == InfluencerInsight.Status.APPROVED:
                messages.success(request, "✅ Seus insights foram validados! Perfil verificado.")
            elif status == InfluencerInsight.Status.SUSPICIOUS:
                messages.warning(request, "⚠️ Identificamos inconsistências nos seus dados. Aguarde revisão.")
            return redirect("promoters:edit_profile")
    else:
        form = InfluencerInsightForm()
    return render(request, "insights/submit_insight.html", {"form": form})


@promoter_required
def my_insights(request):
    promoter = request.user.promoter_profile
    insights = InfluencerInsight.objects.filter(promoter=promoter)
    return render(request, "insights/my_insights.html", {"insights": insights})


def public_insight(request, promoter_pk):
    """Exibe insights públicos de um influenciador para empresas."""
    from promoters.models import PromoterProfile
    promoter = get_object_or_404(PromoterProfile, pk=promoter_pk)
    insights = InfluencerInsight.objects.filter(
        promoter=promoter,
        status=InfluencerInsight.Status.APPROVED
    )
    return render(request, "insights/public_insight.html", {
        "promoter": promoter,
        "insights": insights,
    })
