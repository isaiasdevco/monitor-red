"""Datos de ejemplo para probar el panel sin tener que vigilar varias horas.

Los programas y destinos son inventados (pero parecidos a los de una PC real).
Se recomienda usar un archivo aparte: monitor-red --db demo.db demo
"""

from datetime import datetime, timedelta
import random

from monitor_red.models import AlertaProgramaNuevo, ConexionVista, UbicacionIP
from monitor_red.recolector import Conexion

# (programa, cantidad de destinos, país donde suelen estar sus servidores)
PROGRAMAS = [
    ("chrome.exe", 18, [("US", "United States"), ("BR", "Brazil"), ("EC", "Ecuador")]),
    ("msedge.exe", 9, [("US", "United States"), ("IE", "Ireland")]),
    ("Code.exe", 6, [("US", "United States"), ("NL", "Netherlands")]),
    ("Spotify.exe", 5, [("SE", "Sweden"), ("US", "United States")]),
    ("Discord.exe", 5, [("US", "United States"), ("DE", "Germany")]),
    ("OneDrive.exe", 4, [("US", "United States"), ("IE", "Ireland")]),
    ("svchost.exe", 4, [("US", "United States")]),
    ("WhatsApp.exe", 3, [("US", "United States"), ("DE", "Germany")]),
    ("steam.exe", 3, [("US", "United States"), ("CL", "Chile")]),
    ("python.exe", 2, [("US", "United States"), ("GB", "United Kingdom")]),
    ("Zoom.exe", 2, [("US", "United States"), ("CO", "Colombia")]),
    ("git-remote-https.exe", 1, [("US", "United States")]),
]

# Programas que aparecen "hoy" por primera vez
NUEVOS = [("AnyDesk.exe", "DE", "Germany"), ("updater_x.exe", "RU", "Russia")]


def _ip_inventada(azar: random.Random) -> str:
    # Rangos públicos al azar; no corresponden a ningún servicio en particular
    return f"{azar.randint(23, 213)}.{azar.randint(0, 255)}.{azar.randint(0, 255)}.{azar.randint(1, 254)}"


def cargar_demo(semilla: int = 7) -> int:
    """Borra lo que haya y carga los datos de ejemplo. Devuelve cuántos destinos creó."""
    azar = random.Random(semilla)
    ahora = datetime.now().replace(second=0, microsecond=0)
    ayer = ahora - timedelta(days=1)

    ConexionVista.objects.all().delete()
    UbicacionIP.objects.all().delete()
    AlertaProgramaNuevo.objects.all().delete()

    filas, ubicaciones = [], {}
    for programa, cantidad, paises in PROGRAMAS:
        for _ in range(cantidad):
            ip = _ip_inventada(azar)
            primera = ayer + timedelta(minutes=azar.randint(0, 600))
            ultima = ahora - timedelta(minutes=azar.randint(0, 300))
            filas.append(
                ConexionVista(
                    programa=programa,
                    protocolo=azar.choice(["TCP", "TCP", "TCP", "UDP"]),
                    ip_remota=ip,
                    puerto_remoto=azar.choice([443, 443, 443, 80, 5228]),
                    primera_vez=primera,
                    ultima_vez=max(primera, ultima),
                    veces_vista=azar.randint(1, 400),
                )
            )
            ubicaciones[ip] = azar.choice(paises)

    for i, (programa, codigo, pais) in enumerate(NUEVOS):
        ip = _ip_inventada(azar)
        cuando = ahora - timedelta(minutes=5 + 20 * i)
        filas.append(
            ConexionVista(
                programa=programa, protocolo="TCP", ip_remota=ip, puerto_remoto=443,
                primera_vez=cuando, ultima_vez=cuando, veces_vista=1,
            )
        )
        ubicaciones[ip] = (codigo, pais)
        AlertaProgramaNuevo.objects.create(
            programa=programa, ip_remota=ip, puerto_remoto=443, creada=cuando
        )

    ConexionVista.objects.bulk_create(filas)
    UbicacionIP.objects.bulk_create(
        UbicacionIP(ip=ip, codigo_pais=c, pais=p) for ip, (c, p) in ubicaciones.items()
    )
    return len(filas)


def conexiones_de_ejemplo(cantidad: int = 25) -> list[Conexion]:
    """Simula las conexiones activas con los destinos más recientes del historial.

    La usa la API cuando MONITOR_RED_DEMO=1, para mostrar el panel (o sacar
    capturas) sin exponer las conexiones reales de la PC.
    """
    conexiones = []
    for i, fila in enumerate(ConexionVista.objects.order_by("-ultima_vez")[:cantidad]):
        conexiones.append(
            Conexion(
                pid=1000 + 4 * (sum(map(ord, fila.programa)) % 2000),
                programa=fila.programa,
                protocolo=fila.protocolo,
                ip_local="192.168.1.20",
                puerto_local=50000 + i,
                ip_remota=fila.ip_remota,
                puerto_remoto=fila.puerto_remoto,
                estado="ESTABLISHED" if fila.protocolo == "TCP" else "NONE",
            )
        )
    return conexiones
