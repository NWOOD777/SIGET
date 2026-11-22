# API 1 — Gestión de Activos y Asignaciones

[Documentación interactiva](http://localhost:8000/api1/docs/) · [Esquema OpenAPI](http://localhost:8000/api1/schema/)

Implementación en [`api_activos_asignaciones`](../../siget_web/api_activos_asignaciones/).

Comprende inventario, catálogos, solicitudes por categoría, aprobación o rechazo, entregas, asignaciones y devoluciones con evaluación inicial.

Los permisos y el alcance de consulta se indican en cada endpoint.

| Métodos | Ruta | Documento |
|---|---|---|
| GET, POST | `/api1/activos/` | [Consultar y registrar activos](activos/listado_y_registro.md) |
| GET, PUT, PATCH, DELETE | `/api1/activos/{id}/` | [Consultar, modificar y eliminar un activo](activos/detalle_y_modificacion.md) |
| GET, POST | `/api1/activos/{id}/qr/` | [Generar, consultar e imprimir etiquetas QR](activos/qr.md) |
| GET | `/api1/activos/identificar/` | [Identificar un equipo por etiqueta o serie](activos/identificacion.md) |
| GET | `/api1/activos/historial/` | [Historial y trazabilidad del equipo](activos/historial.md) |
| GET, POST | `/api1/activos/categorias/` | [Categorías de activos](activos/categorias.md) |
| GET, PUT, PATCH, DELETE | `/api1/activos/categorias/{id}/` | [Categorías de activos](activos/categorias.md) |
| GET, POST | `/api1/activos/marcas/` | [Marcas de activos](activos/marcas.md) |
| GET, PUT, PATCH, DELETE | `/api1/activos/marcas/{id}/` | [Marcas de activos](activos/marcas.md) |
| GET, POST | `/api1/activos/modelos/` | [Modelos de activos](activos/modelos.md) |
| GET, PUT, PATCH, DELETE | `/api1/activos/modelos/{id}/` | [Modelos de activos](activos/modelos.md) |
| GET, POST | `/api1/activos/ubicaciones/` | [Ubicaciones de activos](activos/ubicaciones.md) |
| GET, PUT, PATCH, DELETE | `/api1/activos/ubicaciones/{id}/` | [Ubicaciones de activos](activos/ubicaciones.md) |
| GET | `/api1/activos/estados/` | [Estados de activos](activos/estados.md) |
| GET, POST | `/api1/solicitudes-asignacion/` | [Consultar y crear solicitudes de asignación](solicitudes/listado_y_registro.md) |
| GET | `/api1/solicitudes-asignacion/{id}/` | [Consultar una solicitud](solicitudes/detalle.md) |
| POST | `/api1/solicitudes-asignacion/{id}/aprobar/` | [Aprobar una solicitud](solicitudes/aprobar.md) |
| POST | `/api1/solicitudes-asignacion/{id}/rechazar/` | [Rechazar una solicitud](solicitudes/rechazar.md) |
| POST | `/api1/solicitudes-asignacion/{id}/entregar/` | [Entregar equipo para una solicitud](solicitudes/entregar.md) |
| GET | `/api1/solicitudes-asignacion/estados/` | [Consultar estados de solicitud](solicitudes/estados.md) |
| GET, POST | `/api1/asignaciones/` | [Consultar asignaciones y registrar entrega](asignaciones/listado_y_entrega.md) |
| GET | `/api1/asignaciones/{id}/` | [Consultar una asignación](asignaciones/detalle.md) |
| POST | `/api1/asignaciones/{id}/devolucion/` | [Registrar devolución y evaluación inicial](asignaciones/devolucion.md) |
| GET | `/api1/asignaciones/estados/` | [Consultar estados de asignación](asignaciones/estados.md) |

[Índice general](../README.md)
