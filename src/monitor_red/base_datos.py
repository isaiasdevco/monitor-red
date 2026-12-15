"""Modelo de la base de datos donde se guarda el historial."""

from datetime import datetime

from sqlalchemy import DateTime, Engine, Integer, String, UniqueConstraint, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

RUTA_POR_DEFECTO = "monitor_red.db"


class Base(DeclarativeBase):
    pass


class ConexionVista(Base):
    """Un destino al que se conectó un programa.

    En vez de guardar una fila cada vez que se revisa, se guarda una sola fila
    por programa + destino y se actualiza cuándo se vio por última vez y
    cuántas veces apareció. Así la base de datos no crece sin control.
    """

    __tablename__ = "conexiones_vistas"
    __table_args__ = (
        UniqueConstraint("programa", "protocolo", "ip_remota", "puerto_remoto"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    programa: Mapped[str] = mapped_column(String(255), index=True)
    protocolo: Mapped[str] = mapped_column(String(10))
    ip_remota: Mapped[str] = mapped_column(String(45))
    puerto_remoto: Mapped[int] = mapped_column(Integer)
    primera_vez: Mapped[datetime] = mapped_column(DateTime)
    ultima_vez: Mapped[datetime] = mapped_column(DateTime)
    veces_vista: Mapped[int] = mapped_column(Integer, default=1)


def crear_motor(ruta: str = RUTA_POR_DEFECTO) -> Engine:
    """Abre (o crea) la base de datos SQLite y sus tablas."""
    motor = create_engine(f"sqlite:///{ruta}")
    Base.metadata.create_all(motor)
    return motor
