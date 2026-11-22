# API 2 — Service Desk y Taller

[Documentación interactiva](http://localhost:8000/api2/docs/) · [Esquema OpenAPI](http://localhost:8000/api2/schema/)

Gestiona tickets, órdenes de trabajo, reparaciones, repuestos, reportes y auditoría. Implementación en [`api_service_desk_taller`](../../siget_web/api_service_desk_taller/).
El acceso y las validaciones de cada operación se describen en sus guías.

| Métodos | Ruta | Guía |
|---|---|---|
| GET, POST | `/api2/tickets/` | [Consultar y crear tickets](tickets/listado_y_registro.md) |
| GET | `/api2/tickets/{id}/` | [Detalle del ticket](tickets/detalle.md) |
| POST | `/api2/tickets/{id}/asignar/` | [Asignar o reasignar](tickets/gestion.md#asignar-o-reasignar) |
| POST | `/api2/tickets/{id}/tomar/` | [Tomar un ticket](tickets/gestion.md#tomar-un-ticket-disponible) |
| GET | `/api2/tickets/{id}/atenciones/` | [Consultar mensajes enviados](tickets/gestion.md#consultar-mis-mensajes-enviados) |
| POST | `/api2/tickets/{id}/atenciones/` | [Registrar atención](tickets/gestion.md#registrar-una-atención) |
| PATCH | `/api2/tickets/{id}/estado/` | [Cambiar estado](tickets/gestion.md#cambiar-estado) |
| GET | `/api2/tickets/prioridades/` | [Prioridades](tickets/prioridades.md) |
| GET | `/api2/tickets/estados/` | [Estados](tickets/estados.md) |
| GET | `/api2/tickets/sla/` | [Plazos de atención](tickets/sla.md) |
| GET, POST | `/api2/tickets/{id}/csat/` | [Calificación del servicio](tickets/csat.md) |
| GET | `/api2/tickets/indicadores-csat/` | [Indicadores por técnico](tickets/csat.md#indicadores-por-técnico) |
| GET | `/api2/tickets/indicadores-csat/{id_tecnico}/` | [Indicadores por técnico](tickets/csat.md#indicadores-por-técnico) |
| GET, POST | `/api2/ordenes-trabajo/` | [Consultar y crear OT](ordenes_trabajo/gestion.md) |
| GET | `/api2/ordenes-trabajo/tecnicos-disponibles/` | [Técnicos disponibles](ordenes_trabajo/gestion.md#consultar-técnicos-disponibles) |
| GET | `/api2/ordenes-trabajo/{id}/historial/` | [Historial de la OT](ordenes_trabajo/gestion.md#consultar-historial) |
| POST | `/api2/ordenes-trabajo/{id}/iniciar-reparacion/` | [Iniciar reparación](ordenes_trabajo/gestion.md#iniciar-reparación) |
| POST | `/api2/ordenes-trabajo/{id}/pausar/` | [Pausar OT](ordenes_trabajo/gestion.md#pausar-ot) |
| POST | `/api2/ordenes-trabajo/{id}/reasignar/` | [Reasignar OT](ordenes_trabajo/gestion.md#reasignar-ot) |
| POST | `/api2/ordenes-trabajo/{id}/reanudar/` | [Reanudar OT](ordenes_trabajo/gestion.md#reanudar-ot) |
| POST | `/api2/ordenes-trabajo/{id}/completar/` | [Cierre técnico](ordenes_trabajo/cierre_tecnico_api.md) |
| GET, POST | `/api2/ordenes-trabajo/{id_orden}/repuestos/` | [Consumos de repuestos](ordenes_trabajo/repuestos.md) |
| POST | `/api2/ordenes-trabajo/{id_orden}/repuestos/{id_orden_repuesto}/anular/` | [Anular un consumo](ordenes_trabajo/repuestos.md#anular-una-imputación) |

Las rutas `/api2/repuestos/` exponen el catálogo, las alertas y las operaciones de inventario. El escritorio consulta indicadores de soporte en `/api2/reportes/dashboard/` y el parque tecnológico en `/api2/reportes/parque-ti/`. La [bitácora de auditoría](auditoria/README.md) tiene rutas de consulta y búsqueda de filtros.

## Uso desde el escritorio

- **Administrador:** asigna responsables y consulta la información de soporte.
- **Técnico:** toma y atiende sus tickets, registra diagnósticos, gestiona las OT
  y utiliza repuestos durante la reparación.
- **Solicitante, en el portal:** revisa sus tickets y califica el servicio cuando
  están cerrados.

El [cierre técnico en el escritorio](ordenes_trabajo/cierre_tecnico_escritorio.md)
permite completar una reparación o registrar el descarte de un equipo. El historial
conserva diagnósticos, cambios de estado y consumos anteriores.

[Índice de APIs](../README.md) · [Gestión de tickets](tickets/gestion.md)
