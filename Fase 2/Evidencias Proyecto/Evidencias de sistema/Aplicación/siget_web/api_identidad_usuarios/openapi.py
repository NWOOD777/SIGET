"""Esquemas de autenticación utilizados por las APIs de SIGET."""
from drf_spectacular.extensions import OpenApiAuthenticationExtension


class SigetBearerScheme(OpenApiAuthenticationExtension):
    target_class = "api_identidad_usuarios.authentication.SigetAccessTokenAuthentication"
    name = "BearerAuth"

    def get_security_definition(self, auto_schema):
        return {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Access token de Auth0 para una cuenta SIGET activa.",
        }


class SigetSessionScheme(OpenApiAuthenticationExtension):
    target_class = "api_identidad_usuarios.authentication.SigetSessionAuthentication"
    name = "SessionAuth"

    def get_security_definition(self, auto_schema):
        return {
            "type": "apiKey",
            "in": "cookie",
            "name": "sessionid",
            "description": "Sesión del portal. Las escrituras requieren X-CSRFToken.",
        }
