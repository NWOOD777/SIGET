# SIGET

## Sistema Integral de Gestión de Equipos y Soporte Tecnológico

**SIGET** es una solución que centraliza la gestión de activos tecnológicos y los procesos de soporte TI de una organización.

El sistema permite administrar el ciclo de vida de los equipos tecnológicos, desde su registro y asignación hasta su devolución, mantenimiento y soporte, integrando además una **Mesa de Ayuda (Service Desk)** para la gestión y seguimiento de incidentes.

Proyecto desarrollado para la asignatura **Capstone de Ingeniería en Informática — Duoc UC**.

---

## Usuarios del sistema

| Perfil | Responsabilidad |
|---|---|
| **Usuario solicitante** | Consultar equipos, realizar solicitudes y gestionar tickets de soporte. |
| **Técnico de soporte** | Gestionar asignaciones, devoluciones, tickets, diagnósticos, reparaciones y mantenimiento. |
| **Administrador del sistema** | Administrar activos, usuarios, roles, permisos y procesos administrativos. |

---

## Componentes principales

| Componente | Función |
|---|---|
| Plataforma Web | Autoservicio del Usuario solicitante. |
| Aplicación de Escritorio PySide6 | Operaciones del Técnico de soporte y del Administrador. |
| Backend Django / Django REST Framework | Reglas de negocio, permisos y servicios REST compartidos. |
| PostgreSQL | Persistencia de usuarios, activos, asignaciones, soporte y trazabilidad. |

Los servicios del backend y sus integraciones se describen en la [organización de las APIs](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20sistema/Aplicación/api_docs/organizacion.md).

---

## Arquitectura general

```text
                         ┌──────────────────────┐
                         │        Auth0         │
                         │   Autenticación      │
                         └──────────┬───────────┘
                                    │
                                    ▼
┌─────────────────────┐    ┌───────────────────────┐
│   Plataforma Web    │───▶│                       │
│      Django         │    │   Backend Django /    │
└─────────────────────┘    │ Django REST Framework │
                           │                       │
┌─────────────────────┐    │   Lógica de negocio  │
│    Aplicación de    │───▶│   APIs REST / RBAC   │
│ Escritorio PySide6  │    │                       │
└─────────────────────┘    └───────────┬───────────┘
                                       │
                                       ▼
                              ┌─────────────────┐
                              │   PostgreSQL    │
                              │ Base de Datos   │
                              └─────────────────┘
```

La **Plataforma Web** y la **Aplicación de Escritorio** comparten un servidor Django y una base PostgreSQL. El backend organiza sus APIs propias en tres paquetes: Gestión de Activos y Asignaciones, Service Desk y Taller e Identidad y Usuarios.

---

## Tecnologías

| Área | Tecnología |
|---|---|
| **Backend** | Python, Django |
| **API REST** | Django REST Framework |
| **Base de datos** | PostgreSQL |
| **Plataforma Web** | Django, HTML5, CSS3, JavaScript |
| **Aplicación de Escritorio** | Python, PySide6 |
| **Autenticación** | Auth0, OAuth 2.0, OpenID Connect |
| **Contenedores** | Docker, Docker Compose |
| **Control de versiones** | Git, GitHub |

---

## Estructura del repositorio

El repositorio organiza las evidencias académicas, documentación técnica y desarrollo del sistema de acuerdo con las distintas fases del proyecto Capstone.

```text
SIGET/
├── Fase 1/
│   ├── Evidencias Grupales/
│   └── Evidencias Individuales/
│
├── Fase 2/
│   ├── Evidencias Grupales/
│   ├── Evidencias Individuales/
│   └── Evidencias Proyecto/
│       │
│       ├── Evidencias de documentación/
│       └── Evidencias de sistema/
│           ├── Aplicación/
│           │   ├── siget_web/
│           │   ├── siget_desktop/
│           │   ├── requirements.txt
│           │   ├── api_docs/
│           │   ├── docker-compose.yml
│           │   └── README.md
│           │
│           └── Base de datos/
│               └── init_siget_bd.sql
│
├── Fase 3/
│   ├── Evidencias Grupales/
│   └── Evidencias Individuales/
│
├── ruff.toml
├── pyrightconfig.json
└── README.md
```

La estructura muestra las carpetas principales. Las instrucciones de ejecución
y pruebas están en el README de la aplicación.

---

## Documentación y aplicación

| Recurso | Ubicación |
|---|---|
| Ejecución, dependencias y pruebas | [README de la aplicación](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20sistema/Aplicación/README.md) |
| Variables de entorno y registro de clientes | [Configuración de la aplicación](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20sistema/Aplicación/Manual%20de%20instalaci%C3%B3n%20del%20sistema.md#configurar-el-servidor) |
| Contratos y endpoints | [Índice de las APIs](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20sistema/Aplicación/api_docs/README.md) |
| Modelo e inicialización de PostgreSQL | [init_siget_bd.sql](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20sistema/Base%20de%20datos/init_siget_bd.sql) |
| Arquitectura y diagramas | [Arquitectura](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20documentación/Arquitectura/) |
| Acta, responsabilidades y seguimiento | [Gestión del Proyecto](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20documentaci%C3%B3n/Gesti%C3%B3n%20del%20Proyecto/) |
| Historias de usuario y requisitos no funcionales | [Requisitos](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20documentaci%C3%B3n/Requisitos/) |
| Planificación, retrospectivas y cierre metodológico | [Scrum](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20documentaci%C3%B3n/Scrum/) |
| Diccionario de datos | [Modelo de Datos](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20documentaci%C3%B3n/Modelo%20de%20Datos/) |
| Plan de pruebas y listado de defectos | [Pruebas](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20documentaci%C3%B3n/Pruebas/) |
| Guía para el portal y el escritorio | [Manuales](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20documentaci%C3%B3n/Manuales/) |

### Revisión estática de la aplicación

Ruff revisa errores básicos y el orden de las importaciones. Pyright comprueba
los tipos del código Python. Sus configuraciones están en [ruff.toml](ruff.toml)
y [pyrightconfig.json](pyrightconfig.json) y se aplican al backend y al escritorio.

Después de [instalar las dependencias compartidas](Fase%202/Evidencias%20Proyecto/Evidencias%20de%20sistema/Aplicación/README.md#dependencias-locales), ejecutar desde la raíz de SIGET con `.venv` activo:

```bash
ruff check .
pyright
```

Para corregir automáticamente el orden de imports y otros casos seguros se utiliza `ruff check . --fix`. Estas revisiones complementan las pruebas automatizadas de la aplicación.


## Metodología de trabajo

El desarrollo se organiza mediante Scrum. Las evidencias de planificación, seguimiento y retrospectivas se conservan en la carpeta de metodología. Git y GitHub mantienen el historial de versiones del sistema.

## Integrantes y roles

| Integrante | Rol Scrum |
|---|---|
| Joaquín Riquelme | Product Owner y desarrollo |
| Diego Alcaino | Scrum Master y desarrollo |
| Ignacio Troncoso | Desarrollo |

Los tres integrantes participan en implementación, pruebas y documentación. La
distribución de responsabilidades está en la matriz RACI y la definición de roles Scrum.

## Evidencias académicas

Las carpetas `Fase 1`, `Fase 2` y `Fase 3` organizan las evidencias grupales e individuales de cada etapa. La segunda fase reúne además la documentación y el sistema implementado, según la estructura del repositorio.

**Duoc UC — Escuela de Informática y Telecomunicaciones**  
**Ingeniería en Informática — Capstone**
