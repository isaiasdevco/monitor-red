"""Guarda y consulta el historial de conexiones."""

from datetime import datetime

from sqlalchemy import Engine, func, select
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


def resumen_por_programa(motor: Engine) -> list[tuple[str, int, datetime]]:
    """Devuelve (programa, destinos distintos, última vez visto), ordenado
    por los programas que se conectan a más destinos."""
    consulta = (
        select(
            ConexionVista.programa,
            func.count(ConexionVista.id).label("destinos"),
            func.max(ConexionVista.ultima_vez).label("ultima_vez"),
        )
        .group_by(ConexionVista.programa)
        .order_by(func.count(ConexionVista.id).desc(), ConexionVista.programa)
    )
    with Session(motor) as sesion:
        return [tuple(fila) for fila in sesion.execute(consulta)]


def destinos_de(motor: Engine, programa: str) -> list[ConexionVista]:
    """Todos los destinos de un programa, del más reciente al más antiguo."""
    consulta = (
        select(ConexionVista)
        .where(ConexionVista.programa.ilike(f"%{programa}%"))
        .order_by(ConexionVista.ultima_vez.desc())
    )
    with Session(motor) as sesion:
        filas = list(sesion.scalars(consulta))
        sesion.expunge_all()
    return filas
