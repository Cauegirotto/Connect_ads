"""
ConnectAds — URL Configuration
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

from django.http import JsonResponse

from core.views import HomeView


def health(request):
    return JsonResponse({"status": "ok", "version": "8.0.0"})


urlpatterns = [
    path("health/", health, name="health"),
    path("admin/", admin.site.urls),
    path("", HomeView.as_view(), name="home"),
    path("painel/", include("dashboard.urls", namespace="dashboard")),
    path("accounts/", include("accounts.urls", namespace="accounts")),
    path("empresas/", include("companies.urls", namespace="companies")),
    path("divulgadores/", include("promoters.urls", namespace="promoters")),
    path("campanhas/", include("campaigns.urls", namespace="campaigns")),
    path("propostas/", include("proposals.urls", namespace="proposals")),
    path("entregas/", include("deliveries.urls", namespace="deliveries")),
    path("pagamentos/", include("payments.urls", namespace="payments")),
    path("avaliacoes/", include("reviews.urls", namespace="reviews")),
    path("notificacoes/", include("notifications.urls", namespace="notifications")),
    path("mensagens/", include("messaging.urls", namespace="messaging")),
    path("planos/", include("plans.urls", namespace="plans")),
    path("insights/", include("insights.urls", namespace="insights")),
]

handler403 = "django.views.defaults.permission_denied"
handler404 = "django.views.defaults.page_not_found"
handler500 = "django.views.defaults.server_error"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.SERVE_MEDIA:
    urlpatterns += [
        re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
    ]
