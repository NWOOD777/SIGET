"""Generadores OpenAPI con metadatos independientes para las APIs de SIGET."""
from drf_spectacular.generators import SchemaGenerator
from drf_spectacular.openapi import AutoSchema


class GeneradorAPI(SchemaGenerator):
    titulo = "SIGET"
    descripcion = ""

    def get_schema(self, request=None, public=False):
        esquema = super().get_schema(request=request, public=public)
        esquema["info"].update(title=self.titulo, description=self.descripcion)
        return esquema


class GeneradorActivos(GeneradorAPI):
    titulo = "API 1 · Gestión de Activos y Asignaciones"
    descripcion = "Inventario, catálogos, solicitudes, entregas y devoluciones."


class GeneradorTaller(GeneradorAPI):
    titulo = "API 2 · Service Desk y Taller"
    descripcion = "Tickets, taller, repuestos, reportes y auditoría."


class GeneradorIdentidad(GeneradorAPI):
    titulo = "API 3 · Identidad y Usuarios"
    descripcion = "Perfil, aprovisionamiento, roles y permisos de SIGET."


class EsquemaConAutenticacion(AutoSchema):
    """Describe vistas que comprueban el acceso dentro del método de atención."""

    def get_auth(self):
        return [requisito for requisito in super().get_auth() if requisito]
