"""Rutas REST de Service Desk y Taller/Reparaciones."""
from django.urls import include, path

urlpatterns = [
    path("tickets/", include("api_service_desk_taller.tickets.urls")),
    path("ordenes-trabajo/", include("api_service_desk_taller.ordenes_trabajo.urls")),
    path("repuestos/", include("api_service_desk_taller.repuestos.urls")),
    path("reportes/", include("api_service_desk_taller.reportes.urls")),
    path("auditoria/", include("api_service_desk_taller.auditoria.urls")),
]
