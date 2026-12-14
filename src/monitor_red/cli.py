"""Muestra las conexiones activas en una tabla en la consola."""

import argparse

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


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Muestra qué programas se conectan a internet."
    )
    parser.add_argument(
        "-p", "--programa", help="mostrar solo los programas que contengan este texto"
    )
    args = parser.parse_args()

    conexiones = filtrar(obtener_conexiones(), args.programa)
    print(formatear_tabla(conexiones))


if __name__ == "__main__":
    main()
