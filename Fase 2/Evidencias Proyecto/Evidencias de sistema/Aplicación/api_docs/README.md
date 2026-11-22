# Documentación de las APIs de SIGET

| API | Operaciones |
|---|---|
| [1 · Gestión de Activos y Asignaciones](api_1_activos_asignaciones/README.md) | Inventario, catálogos, solicitudes, entregas y devoluciones. |
| [2 · Service Desk y Taller](api_2_service_desk_taller/README.md) | Tickets, órdenes de trabajo, repuestos, reportes y [consulta de auditoría](api_2_service_desk_taller/auditoria/README.md). |
| [3 · Identidad y Usuarios](api_3_identidad_usuarios/README.md) | Perfil, aprovisionamiento, roles y permisos de SIGET. |
| [APIs externas](externas/README.md) | Autenticación con Auth0, correo transaccional con Resend y generación QR con QR Server. |

Consulta la [organización del backend](organizacion.md) para ubicar la implementación. [Uso general y autenticación](uso_general.md) y [respuestas y errores](respuestas_y_errores.md) describen las reglas comunes.

[Ejecución de la aplicación](../README.md) · [Manual de instalación](../Manual%20de%20instalaci%C3%B3n%20del%20sistema.md)

## Documentación interactiva

Con `DJANGO_DEBUG=True` y el servidor local encendido, abre el área que deseas consultar. Con `DJANGO_DEBUG=False`, las rutas de documentación y sus esquemas responden 404.

| API | Swagger UI | Esquema OpenAPI |
|---|---|---|
| Activos y Asignaciones | [/api1/docs/](http://localhost:8000/api1/docs/) | [/api1/schema/](http://localhost:8000/api1/schema/) |
| Service Desk y Taller | [/api2/docs/](http://localhost:8000/api2/docs/) | [/api2/schema/](http://localhost:8000/api2/schema/) |
| Identidad y Usuarios | [/api3/docs/](http://localhost:8000/api3/docs/) | [/api3/schema/](http://localhost:8000/api3/schema/) |

Cada página muestra los endpoints de su API, los parámetros y los cuerpos de entrada definidos por los serializadores. Los esquemas se pueden obtener en JSON con `?format=json`.

La consulta de la documentación es pública. Para ejecutar operaciones desde Swagger, pulsa **Authorize** e introduce un access token de Auth0 de una cuenta SIGET activa. Los permisos de cada operación se validan en el servidor. Las credenciales ingresadas se pierden al recargar la página. Las peticiones con sesión del portal requieren además el encabezado CSRF para escribir.

Swagger y sus recursos se incluyen en la instalación habitual de SIGET y se sirven desde la propia aplicación.
