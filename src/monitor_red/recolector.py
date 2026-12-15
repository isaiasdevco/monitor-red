"""Lee las conexiones de red activas del sistema usando psutil."""

from dataclasses import dataclass
import ipaddress
import socket

import psutil


@dataclass(frozen=True)
class Conexion:
    pid: int | None
    programa: str
    protocolo: str
    ip_local: str
    puerto_local: int
    ip_remota: str
    puerto_remoto: int
    estado: str


def _protocolo(tipo: int) -> str:
    if tipo == socket.SOCK_STREAM:
        return "TCP"
    if tipo == socket.SOCK_DGRAM:
        return "UDP"
    return "OTRO"


def nombre_del_proceso(pid: int | None) -> str:
    """Devuelve el nombre del programa o un texto si no se puede leer."""
    if not pid:
        return "Sistema"
    try:
        return psutil.Process(pid).name()
    except psutil.NoSuchProcess:
        return "Proceso terminado"
    except psutil.AccessDenied:
        return "Acceso denegado"


def es_local(ip: str) -> bool:
    """True si la IP es de la propia computadora (127.0.0.1, ::1)."""
    try:
        return ipaddress.ip_address(ip).is_loopback
    except ValueError:
        return False


def obtener_conexiones(incluir_locales: bool = False) -> list[Conexion]:
    """Lista las conexiones que tienen una dirección remota.

    Por defecto ignora las conexiones de la PC consigo misma, porque no salen
    a internet y solo agregan ruido.
    """
    conexiones = []
    nombres: dict[int | None, str] = {}

    for c in psutil.net_connections(kind="inet"):
        if not c.raddr:
            continue
        if not incluir_locales and es_local(c.raddr.ip):
            continue

        if c.pid not in nombres:
            nombres[c.pid] = nombre_del_proceso(c.pid)

        conexiones.append(
            Conexion(
                pid=c.pid,
                programa=nombres[c.pid],
                protocolo=_protocolo(c.type),
                ip_local=c.laddr.ip,
                puerto_local=c.laddr.port,
                ip_remota=c.raddr.ip,
                puerto_remoto=c.raddr.port,
                estado=c.status,
            )
        )

    return conexiones
