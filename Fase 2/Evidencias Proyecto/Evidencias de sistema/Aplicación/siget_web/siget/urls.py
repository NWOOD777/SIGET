"""
URL configuration for siget project.
"""
from django.contrib import admin
from django.urls import include, path

from api_identidad_usuarios.views import inicio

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
