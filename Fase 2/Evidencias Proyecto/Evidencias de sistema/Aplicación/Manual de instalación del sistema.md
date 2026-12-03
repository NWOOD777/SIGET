# Manual de instalación del sistema

SIGET consta de un portal web, una base PostgreSQL, un servicio de correo y una aplicación de escritorio. Instala el servidor con Docker Compose y prepara el escritorio en el sistema operativo donde se utilizará.

## Requisitos y carpeta de trabajo

- Docker con Compose v2 en el servidor. En Windows, inicia Docker Desktop con contenedores Linux antes de ejecutar los comandos.
- Acceso a Auth0 para configurar el inicio de sesión y a Resend para habilitar el correo transaccional. El servidor necesita conectividad hacia los proveedores.
- Python 3.12 o superior y un entorno gráfico para ejecutar el escritorio desde el código o compilarlo. El equipo que reciba el ejecutable compilado puede abrirlo sin instalar Python.

Clona el repositorio y entra en `Aplicación`. Ejecuta los comandos de esta guía desde esa carpeta, salvo que se indique lo contrario.

```bash
git clone https://github.com/NWOOD777/SIGET.git
cd "SIGET/Fase 2/Evidencias Proyecto/Evidencias de sistema/Aplicación"
```

## Configurar el servidor

Si todavía no existe `.env`, copia [`.env.example`](.env.example). Completa los valores del entorno y conserva el archivo fuera del control de versiones. El archivo contiene credenciales del servidor.

```bash
# Linux
cp -n .env.example .env
```

```powershell
# Windows PowerShell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

### Django y PostgreSQL

| Variables | Uso |
|---|---|
| `DJANGO_SECRET_KEY` | Clave privada de Django. Configura un valor propio para cada instalación. |
| `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS` | Modo de desarrollo y hosts permitidos, separados por comas. |
| `SIGET_PUBLIC_URL` | Dirección del backend para Web, Escritorio y enlaces de correo. En local, usa `http://localhost:8000`. |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Nombre y credenciales de la base. |
| `POSTGRES_HOST`, `POSTGRES_PORT` | Compose configura la conexión interna como `postgres:5432`. Fuera de Compose se usan los valores del entorno local. |

El Compose incluido publica el portal en `127.0.0.1:8000` con el servidor de desarrollo de Django. Para usarlo desde otros equipos, publica el backend en un entorno de despliegue con HTTPS, configura esa URL en el servidor y en el escritorio y registra las URL correspondientes en Auth0.

### Identidad y clientes Auth0

1. Registra el portal y el escritorio como aplicaciones separadas. Para el portal, autoriza `{SIGET_PUBLIC_URL}/auth/callback/`. Para el cliente Native, activa Authorization Code con PKCE y autoriza `http://127.0.0.1:42813/callback`, o la variante con el puerto elegido.
2. Registra la API de SIGET con firma RS256. Usa su Identifier como `AUTH0_API_AUDIENCE` en el servidor y el escritorio.
3. Habilita la conexión de usuarios para inicio de sesión, recuperación y aprovisionamiento. Autoriza las URL de cierre de sesión de los clientes según las rutas y valores de [cierre de sesión](api_docs/externas/auth0/cerrar_sesion.md).
4. Autoriza el cliente de administración para acceder a la Management API. Su audiencia corresponde a ese servicio y se configura de forma independiente de la API de SIGET. Consulta [creación de usuarios](api_docs/externas/auth0/crear_usuario.md) y [recuperación de acceso](api_docs/externas/auth0/recuperacion.md).

| Variables | Uso |
|---|---|
| `AUTH0_DOMAIN` | Dominio del proveedor, sin `https://`. |
| `AUTH0_CLIENT_ID`, `AUTH0_CLIENT_SECRET` | Credenciales de la aplicación Web. |
| `AUTH0_DB_CONNECTION` | Nombre de la conexión de usuarios. |
| `AUTH0_MGMT_CLIENT_ID`, `AUTH0_MGMT_CLIENT_SECRET` | Credenciales administrativas del backend. Si se omiten, Django utiliza las de la aplicación Web. |
| `AUTH0_MGMT_AUDIENCE` | Audiencia de Management API. Si se omite, se deriva como `https://{AUTH0_DOMAIN}/api/v2/`. |
| `AUTH0_API_AUDIENCE` | Identifier de la API de SIGET en Auth0. |
| `AUTH0_API_ALLOWED_CLIENT_IDS` | Lista opcional de clientes permitidos, separados por comas. |
| `AUTH0_DESKTOP_CLIENT_ID` | Identificador público de la aplicación Native. |
| `AUTH0_DESKTOP_CALLBACK_PORT` | Puerto del retorno local del escritorio. El valor predeterminado es `42813`. |
| `AUTH0_JWKS_CACHE_SEGUNDOS`, `AUTH0_TOKEN_LEEWAY`, `AUTH0_HTTP_TIMEOUT` | Caché de claves públicas, tolerancia de reloj y tiempo de espera de Auth0, en segundos. |

### Correo y códigos QR

Para enviar avisos de SIGET, configura `RESEND_API_KEY` y `RESEND_FROM_EMAIL` con una clave de envío y un remitente de un dominio verificado en Resend. `RESEND_TIMEOUT_SECONDS`, `RESEND_MAX_ATTEMPTS` y `RESEND_RETRY_SECONDS` controlan los reintentos. Consulta la [referencia de Resend](api_docs/externas/resend/README.md). El correo para configurar o recuperar la contraseña lo gestiona Auth0.

El servidor genera etiquetas con `QR_SERVER_URL`. La API de QR Server es pública. `QR_SERVER_CONNECT_TIMEOUT_SECONDS`, `QR_SERVER_READ_TIMEOUT_SECONDS` y `QR_SERVER_SIZE` ajustan la conexión y el tamaño. Consulta la [referencia de QR Server](api_docs/externas/qrserver/README.md).

## Construir y encender el servidor

```bash
docker compose up -d --build
docker compose ps
```

Para comprobar una compilación sin caché, ejecuta `docker compose build --no-cache web` desde `Aplicación`. Si usas Docker directamente, ejecuta `docker build --no-cache -t siget-web siget_web` desde ese mismo directorio.

`postgres` ejecuta [`init_siget_bd.sql`](../Base%20de%20datos/init_siget_bd.sql) al crear un volumen vacío. `web` aplica las migraciones de Django al iniciar y publica el portal y las APIs. `correo` procesa los avisos y recordatorios. Abre [http://localhost:8000/](http://localhost:8000/) para comprobar que aparece la pantalla de acceso.

En la primera instalación, reemplaza los datos del ejemplo por los del responsable y crea el primer administrador.

```bash
docker compose exec web python manage.py primer_admin --email admin@ejemplo.cl --rut 12.345.678-5 --nombres "Nombre" --apellidos "Apellido"
```

El comando crea la cuenta y solicita el correo para definir la contraseña. Si el envío falla, solicita **Recuperar acceso** desde el portal una vez revisada la configuración de correo en Auth0. Con el administrador habilitado, abre el escritorio para aprovisionar las demás cuentas.

Si el portal no carga, revisa el estado y los registros.

```bash
docker compose ps
docker compose logs --tail 100 web postgres correo
docker compose exec web python manage.py check
```

Detén los servicios con `docker compose down` para conservar el volumen. Consulta [Respaldo y recuperación](respaldo_y_recuperacion.md) antes de restaurar o reemplazar datos.

## Abrir el escritorio desde el código

Crea el entorno virtual en `Aplicación`; los iniciadores también admiten el entorno virtual de la raíz de SIGET.

**Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./iniciar_escritorio.sh
```

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\iniciar_escritorio.bat
```

Con el entorno virtual activado también puedes ejecutar `python -m siget_desktop.main`. Si necesitas abrir dos sesiones del escritorio, pasa un `--perfil` distinto a cada iniciador y completa un inicio de sesión antes de comenzar el siguiente. Los perfiles locales separan las sesiones y el servidor determina los permisos de cada cuenta.

## Construir y distribuir el ejecutable de escritorio

Ejecuta el [script de construcción](construir_escritorio.py) en el sistema operativo y la arquitectura donde se usará el ejecutable.

**Linux**

```bash
python3 construir_escritorio.py
```

**Windows PowerShell**

```powershell
py -3 construir_escritorio.py
```

En Windows puedes usar `python` si tu instalación no incluye `py`. El script reutiliza el entorno virtual activo o busca `.venv` en la raíz de SIGET y en `Aplicación`. Si hace falta, crea uno en `Aplicación` e instala las dependencias de escritorio y PyInstaller. Para elegir la carpeta de salida usa `--salida RUTA`. En Windows, `--consola` permite ver errores de arranque al abrir el ejecutable desde PowerShell.

Copia el archivo `SIGET.exe` de Windows o `SIGET` de Linux desde `SIGET-compilaciones`, dentro de la carpeta del usuario. En Windows, ábrelo con doble clic. En Linux, ejecútalo con `./SIGET`. Si perdió el permiso de ejecución al copiarlo, recupera el permiso con `chmod +x SIGET`. En Linux, prueba la compilación en la versión más antigua de la distribución que necesites soportar. El ejecutable sigue utilizando las bibliotecas gráficas del sistema.

### Configuración pública del escritorio

El cliente lee solo las variables de esta tabla. La versión compilada incluye los valores públicos vigentes al construirla. Las variables de entorno permiten sustituirlos tanto al compilar como al ejecutar. Mantén `.env` y las claves privadas en el servidor.

| Variable | Uso |
|---|---|
| `SIGET_PUBLIC_URL` | URL del backend. Usa `localhost` si el servidor corre en el mismo equipo y una URL accesible si está en otro. |
| `AUTH0_DOMAIN`, `AUTH0_API_AUDIENCE`, `AUTH0_DESKTOP_CLIENT_ID` | Dominio, audiencia de SIGET e identificador Native. |
| `AUTH0_DESKTOP_CALLBACK_PORT` | Puerto de retorno en el equipo que ejecuta el escritorio. |
| `SIGET_HTTP_TIMEOUT` | Tiempo máximo de una consulta, en segundos. |

Para entregar un ejecutable listo para abrir, compílalo con la URL del entorno de destino. Desde una carpeta vacía, abre el archivo, inicia sesión con una cuenta autorizada y comprueba que el navegador regrese al escritorio. Consulta un activo y, con permisos de administrador, prueba la vista previa de una etiqueta QR y una exportación. Repite la comprobación para cada plataforma de destino.
