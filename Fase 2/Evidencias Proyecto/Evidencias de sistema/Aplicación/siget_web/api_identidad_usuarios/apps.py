from django.apps import AppConfig


class UsuariosConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = "api_identidad_usuarios"
    label = "usuarios"

    def ready(self):
        from . import openapi  # noqa: F401
