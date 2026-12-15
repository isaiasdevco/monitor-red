"""Muestra las conexiones activas en una tabla en la consola."""

import argparse
from datetime import datetime
import time

from monitor_red.base_datos import RUTA_POR_DEFECTO, crear_motor
from monitor_red.historial import guardar
from monitor_red.recolector import Conexion, obtener_conexiones

COLUMNAS = [
    ("Programa", 24),
    ("PID", 7),
    ("Proto", 5),
    ("Destino", 42),
    ("Estado", 12),
]


def _recortar(texto: str, ancho: int) -> str:
    if len(texto) <= ancho:
        return texto.ljust(ancho)
    return texto[: ancho - 3] + "..."


def _destino(c: Conexion) -> str:
    # Las IPv6 llevan corchetes para no confundir el puerto
    if ":" in c.ip_remota:
        return f"[{c.ip_remota}]:{c.puerto_remoto}"
    return f"{c.ip_remota}:{c.puerto_remoto}"


def formatear_tabla(conexiones: list[Conexion]) -> str:
    encabezado = " ".join(_recortar(nombre, ancho) for nombre, ancho in COLUMNAS)
    lineas = [encabezado, "-" * len(encabezado)]

    for c in sorted(conexiones, key=lambda c: c.programa.lower()):
        valores = [c.programa, str(c.pid or "-"), c.protocolo, _destino(c), c.estado]
        lineas.append(
            " ".join(_recortar(v, ancho) for v, (_, ancho) in zip(valores, COLUMNAS))
        )

    lineas.append(f"\nTotal: {len(conexiones)} conexiones")
    return "\n".join(lineas)


def filtrar(conexiones: list[Conexion], programa: str | None) -> list[Conexion]:
    if not programa:
        return conexiones
    buscado = programa.lower()
    return [c for c in conexiones if buscado in c.programa.lower()]


def vigilar(ruta_db: str, intervalo: int, veces: int | None) -> None:
    """Revisa las conexiones cada cierto tiempo y las guarda en el historial."""
    motor = crear_motor(ruta_db)
    print(f"Guardando en {ruta_db} cada {intervalo} s. Ctrl+C para detener.")
    revision = 0
    try:
        while veces is None or revision < veces:
            revision += 1
            nuevas = guardar(motor, obtener_conexiones())
            hora = datetime.now().strftime("%H:%M:%S")
            print(f"[{hora}] revisión {revision}: {len(nuevas)} destinos nuevos")
            for fila in nuevas:
                print(f"    + {fila.programa} -> {fila.ip_remota}:{fila.puerto_remoto}")
            if veces is None or revision < veces:
                time.sleep(intervalo)
    except KeyboardInterrupt:
        print("\nDetenido.")


def crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Muestra qué programas se conectan a internet."
    )
    parser.add_argument(
        "--db", default=RUTA_POR_DEFECTO, help="archivo SQLite del historial"
    )
    sub = parser.add_subparsers(dest="comando")

    ver = sub.add_parser("ver", help="ver las conexiones activas (por defecto)")
    ver.add_argument(
        "-p", "--programa", help="mostrar solo los programas que contengan este texto"
    )

    vig = sub.add_parser("vigilar", help="guardar las conexiones cada cierto tiempo")
    vig.add_argument(
        "-i", "--intervalo", type=int, default=10, help="segundos entre revisiones"
    )
    vig.add_argument(
        "-n", "--veces", type=int, help="cantidad de revisiones (sin límite por defecto)"
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    args = crear_parser().parse_args(argv)

    if args.comando == "vigilar":
        vigilar(args.db, args.intervalo, args.veces)
    else:
        programa = getattr(args, "programa", None)
        print(formatear_tabla(filtrar(obtener_conexiones(), programa)))


if __name__ == "__main__":
    main()
