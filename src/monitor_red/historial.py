"""Guarda y consulta el historial de conexiones."""

from datetime import datetime

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from monitor_red.base_datos import ConexionVista
from monitor_red.recolector import Conexion


def _clave(c: Conexion) -> tuple[str, str, str, int]:
    return (c.programa, c.protocolo, c.ip_remota, c.puerto_remoto)


def guardar(
    motor: Engine, conexiones: list[Conexion], ahora: datetime | None = None
) -> list[ConexionVista]:
    """Guarda una revisión de conexiones y devuelve las que son nuevas."""
    ahora = ahora or datetime.now()
    # Un programa puede abrir varias conexiones al mismo destino a la vez;
    # en el historial cuentan como una sola.
    unicas = {_clave(c): c for c in conexiones}
    nuevas = []

    with Session(motor) as sesion:
        for programa, protocolo, ip, puerto in unicas:
            existente = sesion.scalars(
                select(ConexionVista).where(
                    ConexionVista.programa == programa,
                    ConexionVista.protocolo == protocolo,
                    ConexionVista.ip_remota == ip,
                    ConexionVista.puerto_remoto == puerto,
                )
            ).first()

            if existente:
                existente.ultima_vez = ahora
                existente.veces_vista += 1
            else:
                fila = ConexionVista(
                    programa=programa,
                    protocolo=protocolo,
                    ip_remota=ip,
                    puerto_remoto=puerto,
                    primera_vez=ahora,
                    ultima_vez=ahora,
                    veces_vista=1,
                )
                sesion.add(fila)
                nuevas.append(fila)

        sesion.commit()
        for fila in nuevas:
            sesion.refresh(fila)
        sesion.expunge_all()

    return nuevas
