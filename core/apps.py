from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"

    def ready(self):
        # Django 6.1 ainda não traduz o rótulo padrão dos <select> ("- Select an option -").
        from django.db.models import fields
        fields.BLANK_CHOICE_LABEL = "Selecione uma opção"
