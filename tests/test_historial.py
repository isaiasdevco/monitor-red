from datetime import datetime

import pytest

from monitor_red.historial import destinos_de, guardar, resumen_por_programa
from monitor_red.recolector import Conexion

LUNES = datetime(2026, 12, 14, 10, 0)
MARTES = datetime(2026, 12, 15, 10, 0)


# pytest-django crea una base de datos de prueba vacía para cada test
pytestmark = pytest.mark.django_db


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


def test_primera_vez_todo_es_nuevo():
    nuevas = guardar([crear_conexion(), crear_conexion("code.exe")], LUNES)

    assert len(nuevas) == 2


def test_mismo_destino_no_se_duplica():
    guardar([crear_conexion()], LUNES)
    nuevas = guardar([crear_conexion()], MARTES)

    filas = destinos_de("chrome")
    assert nuevas == []
    assert len(filas) == 1
    assert filas[0].veces_vista == 2
    assert filas[0].primera_vez == LUNES
    assert filas[0].ultima_vez == MARTES


def test_varias_conexiones_al_mismo_destino_cuentan_una_vez():
    nuevas = guardar([crear_conexion(), crear_conexion()], LUNES)

    assert len(nuevas) == 1


def test_resumen_ordena_por_cantidad_de_destinos():
    guardar(
        [
            crear_conexion("code.exe", "1.1.1.1"),
            crear_conexion("chrome.exe", "1.1.1.1"),
            crear_conexion("chrome.exe", "8.8.8.8"),
        ],
        LUNES,
    )

    resumen = resumen_por_programa()

    assert [(nombre, destinos) for nombre, destinos, _ in resumen] == [
        ("chrome.exe", 2),
        ("code.exe", 1),
    ]


def test_destinos_de_busca_sin_importar_mayusculas():
    guardar([crear_conexion("Spotify.exe")], LUNES)

    assert len(destinos_de("spotify")) == 1
    assert destinos_de("discord") == []
