# Organización de las APIs

El servidor Django publica tres APIs REST propias. Cada una contiene las vistas, rutas y pruebas de su dominio. Las tres se despliegan juntas y comparten PostgreSQL, el control de acceso y el registro de auditoría.

| API | Paquete en `siget_web` | Rutas públicas |
|---|---|---|
| [1 · Gestión de Activos y Asignaciones](api_1_activos_asignaciones/README.md) | [`api_activos_asignaciones`](../siget_web/api_activos_asignaciones/) | `/api1/activos/`, `/api1/solicitudes-asignacion/`, `/api1/asignaciones/` |
| [2 · Service Desk y Taller](api_2_service_desk_taller/README.md) | [`api_service_desk_taller`](../siget_web/api_service_desk_taller/) | `/api2/tickets/`, `/api2/ordenes-trabajo/`, `/api2/repuestos/`, `/api2/reportes/`, `/api2/auditoria/` |
| [3 · Identidad y Usuarios](api_3_identidad_usuarios/README.md) | [`api_identidad_usuarios`](../siget_web/api_identidad_usuarios/) | `/api3/usuarios/` |

La API 1 administra el inventario, las solicitudes y la custodia de equipos. La API 2 gestiona el soporte, el taller, los repuestos, los reportes y la consulta de la bitácora. Una devolución que requiere revisión puede crear un ticket. El cierre de una orden puede actualizar el estado del activo. Ambos flujos coordinan los servicios de las dos APIs dentro de la misma transacción.

La API 3 expone el perfil de la sesión, el aprovisionamiento y los roles y permisos de SIGET. [Auth0](externas/auth0/README.md) autentica a los usuarios y gestiona la recuperación de acceso. La [consulta de auditoría](api_2_service_desk_taller/auditoria/README.md) pertenece a la API 2 y abarca los eventos registrados por todas las áreas.

Las [integraciones externas](externas/README.md) son Auth0, Resend y QR Server. Un lector QR o de barras funciona como un dispositivo de entrada del escritorio.

[Índice general](README.md)
