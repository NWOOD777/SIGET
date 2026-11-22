"""
URL configuration for siget project.
"""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from api_identidad_usuarios.views import inicio
from siget.documentacion import GeneradorActivos, GeneradorIdentidad, GeneradorTaller

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("api_identidad_usuarios.urls")),
    path("solicitudes/", include("api_activos_asignaciones.asignaciones.web_urls")),
    path("tickets/", include("api_service_desk_taller.tickets.web_urls")),
    path("notificaciones/", include("notificaciones.web_urls")),
    path("api3/usuarios/", include("api_identidad_usuarios.api_urls")),
    path("api1/", include("api_activos_asignaciones.urls")),
    path("api2/", include("api_service_desk_taller.urls")),
    path("", inicio, name="inicio"),
]

if settings.DEBUG:
    urlpatterns += [
        path(
            "api3/schema/",
            SpectacularAPIView.as_view(
                patterns=[path("api3/usuarios/", include("api_identidad_usuarios.api_urls"))],
                generator_class=GeneradorIdentidad,
                authentication_classes=[],
            ),
            name="api3-schema",
        ),
        path(
            "api3/docs/",
            SpectacularSwaggerView.as_view(url_name="api3-schema", title="API 3 · Identidad y Usuarios", authentication_classes=[]),
            name="api3-docs",
        ),
        path(
            "api1/schema/",
            SpectacularAPIView.as_view(
                patterns=[path("api1/", include("api_activos_asignaciones.urls"))],
                generator_class=GeneradorActivos,
                authentication_classes=[],
            ),
            name="api1-schema",
        ),
        path(
            "api1/docs/",
            SpectacularSwaggerView.as_view(url_name="api1-schema", title="API 1 · Gestión de Activos y Asignaciones", authentication_classes=[]),
            name="api1-docs",
        ),
        path(
            "api2/schema/",
            SpectacularAPIView.as_view(
                patterns=[path("api2/", include("api_service_desk_taller.urls"))],
                generator_class=GeneradorTaller,
                authentication_classes=[],
            ),
            name="api2-schema",
        ),
        path(
            "api2/docs/",
            SpectacularSwaggerView.as_view(url_name="api2-schema", title="API 2 · Service Desk y Taller", authentication_classes=[]),
            name="api2-docs",
        ),
    ]
