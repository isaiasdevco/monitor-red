# Monitor de Red

Herramienta para ver en tiempo real qué programas de tu computadora se conectan a internet, a qué direcciones IP y desde qué puerto.

La idea nació de ver que el comando `netstat -ano` da toda la información, pero es difícil de leer: muestra números de proceso (PID) en vez de nombres de programas y no guarda historial.

## Objetivos

- [x] Listar las conexiones activas con el nombre del programa
- [ ] Guardar un historial de conexiones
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
uv run monitor-red --programa chrome
```

> En Windows, algunos procesos del sistema aparecen como "Acceso denegado". Para ver todos los nombres hay que abrir la terminal como administrador.

## Pruebas

```bash
uv run pytest
```

## Estado

En desarrollo.
