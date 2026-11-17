"""Rutas REST de Gestión de Activos y Asignaciones."""
from django.urls import include, path

urlpatterns = [
    path("activos/", include("api_activos_asignaciones.activos.urls")),
    path("solicitudes-asignacion/", include("api_activos_asignaciones.asignaciones.urls_solicitudes")),
    path("asignaciones/", include("api_activos_asignaciones.asignaciones.urls")),
]
