"""Guarda y consulta el historial de conexiones."""

from datetime import datetime

from django.db import transaction
from django.db.models import Count, Max

from monitor_red.models import ConexionVista
from monitor_red.recolector import Conexion


def _clave(c: Conexion) -> tuple[str, str, str, int]:
    return (c.programa, c.protocolo, c.ip_remota, c.puerto_remoto)


@transaction.atomic
def guardar(
    conexiones: list[Conexion], ahora: datetime | None = None
) -> list[ConexionVista]:
    """Guarda una revisión de conexiones y devuelve las que son nuevas."""
    ahora = ahora or datetime.now()
    # Un programa puede abrir varias conexiones al mismo destino a la vez;
    # en el historial cuentan como una sola.
    unicas = {_clave(c): c for c in conexiones}
    nuevas = []

    for programa, protocolo, ip, puerto in unicas:
        fila, creada = ConexionVista.objects.get_or_create(
            programa=programa,
            protocolo=protocolo,
            ip_remota=ip,
            puerto_remoto=puerto,
            defaults={"primera_vez": ahora, "ultima_vez": ahora, "veces_vista": 1},
        )
        if creada:
            nuevas.append(fila)
        else:
            fila.ultima_vez = ahora
            fila.veces_vista += 1
            fila.save(update_fields=["ultima_vez", "veces_vista"])

    return nuevas


def resumen_por_programa() -> list[tuple[str, int, datetime]]:
    """Devuelve (programa, destinos distintos, última vez visto), ordenado
    por los programas que se conectan a más destinos."""
    filas = (
        ConexionVista.objects.values("programa")
        .annotate(destinos=Count("id"), ultima=Max("ultima_vez"))
        .order_by("-destinos", "programa")
    )
    return [(f["programa"], f["destinos"], f["ultima"]) for f in filas]


def destinos_de(programa: str) -> list[ConexionVista]:
    """Todos los destinos de un programa, del más reciente al más antiguo."""
    return list(
        ConexionVista.objects.filter(programa__icontains=programa).order_by(
            "-ultima_vez"
        )
    )
