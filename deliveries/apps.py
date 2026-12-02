from django.apps import AppConfig


class DeliveriesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "deliveries"

    def ready(self):
        try:
            import deliveries.signals  # noqa: F401
        except ImportError:
            pass
