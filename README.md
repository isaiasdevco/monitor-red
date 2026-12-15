# Monitor de Red

[![CI](https://github.com/isaiasdevco/monitor-red/actions/workflows/ci.yml/badge.svg)](https://github.com/isaiasdevco/monitor-red/actions/workflows/ci.yml)

Herramienta para ver en tiempo real qué programas de tu computadora se conectan a internet, a qué direcciones IP, en qué país están esos servidores y cuándo un programa nuevo sale a internet por primera vez.

La idea nació de ver que el comando `netstat -ano` da toda la información, pero es difícil de leer: muestra números de proceso (PID) en vez de nombres de programas y no guarda historial.

![Panel web del monitor de red](docs/capturas/panel.png)

<sub>Captura con datos de ejemplo (`monitor-red demo`), no con conexiones reales.</sub>

## Qué hace

- **CLI** para ver las conexiones activas con el nombre del programa y guardar un historial.
- **API REST** con Django + Django REST Framework que lee ese historial.
- **Panel web** en React (Vite) con una tabla en vivo, gráficos por programa y por país, y modo oscuro.
- **País de cada IP** con el servicio gratuito [ip-api.com](https://ip-api.com) (sin clave), guardado para consultar cada IP una sola vez.
- **Aviso cuando un programa nuevo se conecta** a internet: en la consola, en el panel y como notificación del navegador.

## Cómo funciona

```
 psutil ──► recolector.py ──► monitor-red vigilar ──► SQLite (monitor_red.db)
                                     │                      ▲
                                     ├─► país (ip-api.com)  │  modelos de Django
                                     └─► alertas            │
                                                     API Django REST  (/api/...)
                                                            ▲
                                                            │  fetch cada 3–10 s
                                                     Panel React (Vite)
```

- `vigilar` es el único que **escribe**: cada N segundos lee las conexiones, las guarda y resuelve el país de los destinos nuevos.
- La API solo **lee**. El endpoint `/api/activas/` consulta psutil en cada petición para la tabla en vivo.
- La CLI y la API usan **los mismos modelos de Django**, así leen el mismo archivo de base de datos.

## Requisitos

- Python 3.12 o superior y [uv](https://docs.astral.sh/uv/)
- Node.js 22 (o 20.19 en adelante) para el panel

## Instalación

```bash
git clone https://github.com/isaiasdevco/monitor-red.git
cd monitor-red
uv sync
cd frontend
npm install
```

## Levantar el proyecto

Hacen falta **dos terminales** (tres si además quieres guardar historial real).

**1. Backend (API de Django)** — desde la carpeta del proyecto:

```bash
uv run python manage.py migrate
uv run python manage.py runserver
```

La API queda en http://127.0.0.1:8000/api/.

**2. Frontend (panel React)** — desde `frontend/`:

```bash
npm run dev
```

Abre http://localhost:5173. Vite reenvía las peticiones de `/api` a Django, por eso no hace falta configurar CORS.

**3. Guardar historial** — en otra terminal, desde la carpeta del proyecto:

```bash
uv run monitor-red vigilar
```

> En Windows, algunos procesos del sistema aparecen como "Acceso denegado". Para ver todos los nombres hay que abrir la terminal como administrador.

### Probar con datos de ejemplo

Para ver el panel lleno sin esperar a que `vigilar` junte datos (y sin mostrar las conexiones reales de tu PC):

```bash
uv run monitor-red --db demo.db demo
```

En PowerShell:

```powershell
$env:MONITOR_RED_DB = "demo.db"; $env:MONITOR_RED_DEMO = "1"
uv run python manage.py runserver
```

En bash:

```bash
MONITOR_RED_DB=demo.db MONITOR_RED_DEMO=1 uv run python manage.py runserver
```

Con `MONITOR_RED_DEMO=1` la tabla en vivo se arma con los datos de ejemplo en vez de leer la PC.

![Panel en modo oscuro](docs/capturas/panel-oscuro.png)

## Uso de la CLI

Ver todas las conexiones activas:

```bash
uv run monitor-red
uv run monitor-red ver --programa chrome
```

Guardar el historial cada 10 segundos (Ctrl+C para detener):

```bash
uv run monitor-red vigilar
uv run monitor-red vigilar --intervalo 30 --veces 5
```

Ejemplo de salida:

```
[17:02:04] revisión 4: 2 destinos nuevos
    + chrome.exe -> 142.250.78.4:443 (United States)
    + AnyDesk.exe -> 51.89.12.40:443 (Germany)
    ¡AVISO! AnyDesk.exe se conectó a internet por primera vez
```

Ver qué programas se conectaron a más destinos, o los destinos de uno:

```bash
uv run monitor-red historial
uv run monitor-red historial --programa chrome
```

Para usar otro archivo de base de datos: `uv run monitor-red --db otro.db historial` (o la variable `MONITOR_RED_DB`).

## API

| Método | Ruta | Qué devuelve |
|---|---|---|
| GET | `/api/activas/` | Conexiones abiertas ahora mismo (psutil), con país |
| GET | `/api/historial/?programa=chrome` | Destinos guardados, del más reciente al más antiguo |
| GET | `/api/programas/` | Cantidad de destinos distintos por programa |
| GET | `/api/paises/` | Cantidad de destinos por país |
| GET | `/api/alertas/?pendientes=1` | Programas que se conectaron por primera vez |
| POST | `/api/alertas/<id>/vista/` | Marca una alerta como vista |
| POST | `/api/alertas/vistas/` | Marca todas como vistas |

## Decisiones de diseño

- **Una fila por programa + destino.** Cada vez que se vuelve a ver el mismo destino solo se actualizan `ultima_vez` y `veces_vista`. Así la base de datos no crece sin control aunque se deje vigilando horas.
- **Se ignoran las conexiones de la PC consigo misma** (`127.0.0.1`, `::1`) porque no salen a internet.
- **El país se consulta una sola vez por IP** y se guarda en la tabla `ubicaciones_ip`. Las IPs privadas (`192.168.x.x`, `10.x.x.x`) nunca se envían; se marcan como "Red local". La API nunca consulta internet: solo lee lo guardado.
- **Privacidad:** para saber el país, `vigilar` envía las IPs públicas de destino a ip-api.com. Si no quieres eso, define `MONITOR_RED_SIN_PAIS=1`.
- **La primera revisión no genera alertas.** Si el historial está vacío, todos los programas serían "nuevos"; la primera revisión sirve de punto de partida.
- **De SQLAlchemy a Django.** El historial empezó con SQLAlchemy. Al agregar la API se migró a modelos de Django para tener un solo modelo de datos y migraciones (`manage.py makemigrations`). Si tienes un `monitor_red.db` creado con la versión anterior, bórralo y vuelve a correr `vigilar`.

## Estructura

```
src/monitor_red/   recolector (psutil), CLI, modelos, historial, país, alertas y API
src/config/        ajustes y rutas del proyecto Django
frontend/          panel en React + Vite
tests/             pruebas del backend (pytest + pytest-django)
```

## Pruebas

```bash
uv run pytest
cd frontend
npm test
```

GitHub Actions corre las pruebas del backend en Ubuntu y Windows (Python 3.12 y 3.13), revisa que no falten migraciones y corre el lint, las pruebas y la compilación del panel.

## Estado

Funcional. Ideas para seguir: exportar el historial a CSV y empaquetar el panel para servirlo desde Django.
