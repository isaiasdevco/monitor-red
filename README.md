# Monitor de Red

Herramienta para ver en tiempo real qué programas de tu computadora se conectan a internet, a qué direcciones IP y desde qué puerto.

La idea nació de ver que el comando `netstat -ano` da toda la información, pero es difícil de leer: muestra números de proceso (PID) en vez de nombres de programas y no guarda historial.

## Objetivos

- [x] Listar las conexiones activas con el nombre del programa
- [x] Guardar un historial de conexiones
- [ ] Exponer los datos con una API
- [ ] Panel web para ver las conexiones
- [ ] Avisar cuando un programa nuevo se conecta a internet

## Requisitos

- Python 3.11 o superior
- [uv](https://docs.astral.sh/uv/)

## Instalación

```bash
git clone <url-del-repo>
cd monitor-red
uv sync
```

## Uso

Ver todas las conexiones activas:

```bash
uv run monitor-red
```

Ver solo las de un programa:

```bash
uv run monitor-red ver --programa chrome
```

> En Windows, algunos procesos del sistema aparecen como "Acceso denegado". Para ver todos los nombres hay que abrir la terminal como administrador.

### Historial

Revisar las conexiones cada 10 segundos y guardarlas en `monitor_red.db` (Ctrl+C para detener):

```bash
uv run monitor-red vigilar
uv run monitor-red vigilar --intervalo 30 --veces 5
```

Ver qué programas se conectaron a más destinos:

```bash
uv run monitor-red historial
```

Ver todos los destinos de un programa, con cuántas veces se vio y cuándo:

```bash
uv run monitor-red historial --programa chrome
```

Para usar otro archivo de base de datos: `uv run monitor-red --db otro.db historial`.

### Cómo se guarda

Se guarda **una fila por programa + destino**, no una por cada revisión. Cada vez que se vuelve a ver el mismo destino solo se actualizan `ultima_vez` y `veces_vista`. Así la base de datos no crece sin control aunque se deje vigilando horas.

Las conexiones de la PC consigo misma (`127.0.0.1`, `::1`) se ignoran porque no salen a internet.

## Pruebas

```bash
uv run pytest
```

## Estado

En desarrollo.
