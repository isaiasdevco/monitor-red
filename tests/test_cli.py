import pytest

from monitor_red.cli import filtrar, formatear_tabla
from monitor_red.recolector import Conexion


def crear_conexion(programa="chrome.exe", ip="142.250.0.1", puerto=443):
    return Conexion(
        pid=100,
        programa=programa,
        protocolo="TCP",
        ip_local="192.168.1.10",
        puerto_local=50000,
        ip_remota=ip,
        puerto_remoto=puerto,
        estado="ESTABLISHED",
    )


def test_filtrar_por_programa_sin_importar_mayusculas():
    conexiones = [crear_conexion("chrome.exe"), crear_conexion("Spotify.exe")]

    resultado = filtrar(conexiones, "SPOTIFY")

    assert [c.programa for c in resultado] == ["Spotify.exe"]


def test_filtrar_sin_texto_devuelve_todo():
    conexiones = [crear_conexion(), crear_conexion("code.exe")]

    assert filtrar(conexiones, None) == conexiones


def test_tabla_muestra_destino_y_total():
    tabla = formatear_tabla([crear_conexion()])

    assert "142.250.0.1:443" in tabla
    assert "Total: 1 conexiones" in tabla


def test_tabla_pone_corchetes_en_ipv6():
    tabla = formatear_tabla([crear_conexion(ip="2606:4700::1")])

    assert "[2606:4700::1]:443" in tabla


def test_tabla_recorta_nombres_largos():
    tabla = formatear_tabla([crear_conexion(programa="x" * 40)])

    assert "x" * 21 + "..." in tabla


def test_parser_vigilar_con_valores_por_defecto():
    from monitor_red.cli import crear_parser

    args = crear_parser().parse_args(["vigilar"])

    assert args.comando == "vigilar"
    assert args.intervalo == 10
    assert args.veces is None
    assert args.db is None


def test_parser_sin_comando_es_ver():
    from monitor_red.cli import crear_parser

    assert crear_parser().parse_args([]).comando is None


@pytest.mark.django_db
def test_demo_carga_datos_de_ejemplo():
    from monitor_red.demo import cargar_demo
    from monitor_red.models import AlertaProgramaNuevo, ConexionVista, UbicacionIP

    creados = cargar_demo()
    cargar_demo()  # se puede repetir sin duplicar

    assert ConexionVista.objects.count() == creados
    assert UbicacionIP.objects.count() == creados
    assert AlertaProgramaNuevo.objects.filter(vista=False).count() == 2
