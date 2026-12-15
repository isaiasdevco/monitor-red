"""Muestra las conexiones activas en una tabla en la consola."""

import argparse
from datetime import datetime
import os
import time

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


def _destino_texto(ip: str, puerto: int) -> str:
    # Las IPv6 llevan corchetes para no confundir el puerto
    if ":" in ip:
        return f"[{ip}]:{puerto}"
    return f"{ip}:{puerto}"


def _destino(c: Conexion) -> str:
    return _destino_texto(c.ip_remota, c.puerto_remoto)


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


def preparar_django(ruta_db: str | None = None) -> None:
    """Configura Django y crea las tablas si todavía no existen.

    La CLI usa los mismos modelos que la API, así ambas leen el mismo historial.
    """
    if ruta_db:
        os.environ["MONITOR_RED_DB"] = ruta_db
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.core.management import call_command

    django.setup()
    call_command("migrate", verbosity=0)


def vigilar(intervalo: int, veces: int | None) -> None:
    """Revisa las conexiones cada cierto tiempo y las guarda en el historial."""
    from django.conf import settings

    from monitor_red.alertas import crear_alertas, programas_conocidos
    from monitor_red.geoip import paises_de, resolver_paises
    from monitor_red.historial import guardar

    ruta_db = settings.DATABASES["default"]["NAME"]
    print(f"Guardando en {ruta_db} cada {intervalo} s. Ctrl+C para detener.")
    revision = 0
    try:
        while veces is None or revision < veces:
            revision += 1
            conocidos = programas_conocidos()
            nuevas = guardar(obtener_conexiones())
            alertas = crear_alertas(nuevas, conocidos)
            hora = datetime.now().strftime("%H:%M:%S")
            print(f"[{hora}] revisión {revision}: {len(nuevas)} destinos nuevos")
            resolver_paises([fila.ip_remota for fila in nuevas])
            paises = paises_de(fila.ip_remota for fila in nuevas)
            for fila in nuevas:
                ubicacion = paises.get(fila.ip_remota)
                pais = f" ({ubicacion.pais})" if ubicacion else ""
                destino = _destino_texto(fila.ip_remota, fila.puerto_remoto)
                print(f"    + {fila.programa} -> {destino}{pais}")
            for alerta in alertas:
                print(f"    Â¡AVISO! {alerta.programa} se conectÃ³ a internet por primera vez")
            if veces is None or revision < veces:
                time.sleep(intervalo)
    except KeyboardInterrupt:
        print("\nDetenido.")


def mostrar_historial(programa: str | None) -> None:
    from monitor_red.historial import destinos_de, resumen_por_programa

    formato = "%Y-%m-%d %H:%M"

    if programa:
        filas = destinos_de(programa)
        if not filas:
            print(f"No hay historial para '{programa}'.")
            return
        print(f"{'Programa':<24} {'Destino':<42} {'Visto':>6}  Última vez")
        for f in filas:
            destino = _destino_texto(f.ip_remota, f.puerto_remoto)
            print(
                f"{_recortar(f.programa, 24)} {_recortar(destino, 42)} "
                f"{f.veces_vista:>6}  {f.ultima_vez.strftime(formato)}"
            )
        return

    resumen = resumen_por_programa()
    if not resumen:
        print("El historial está vacío. Usa 'monitor-red vigilar' primero.")
        return
    print(f"{'Programa':<30} {'Destinos':>8}  Última vez")
    for nombre, destinos, ultima in resumen:
        print(f"{_recortar(nombre, 30)} {destinos:>8}  {ultima.strftime(formato)}")


def crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Muestra qué programas se conectan a internet."
    )
    parser.add_argument(
        "--db", help="archivo SQLite del historial (por defecto monitor_red.db)"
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

    his = sub.add_parser("historial", help="ver lo guardado en el historial")
    his.add_argument("-p", "--programa", help="ver los destinos de un programa")

    sub.add_parser(
        "demo", help="borrar el historial y cargar datos de ejemplo (usar con --db)"
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    args = crear_parser().parse_args(argv)

    if args.comando == "vigilar":
        preparar_django(args.db)
        vigilar(args.intervalo, args.veces)
    elif args.comando == "historial":
        preparar_django(args.db)
        mostrar_historial(args.programa)
    elif args.comando == "demo":
        preparar_django(args.db)
        from monitor_red.demo import cargar_demo

        print(f"Datos de ejemplo cargados: {cargar_demo()} destinos.")
    else:
        programa = getattr(args, "programa", None)
        print(formatear_tabla(filtrar(obtener_conexiones(), programa)))


if __name__ == "__main__":
    main()
