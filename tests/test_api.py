from datetime import datetime

import pytest
from rest_framework.test import APIClient

from monitor_red import views
from monitor_red.historial import guardar
from monitor_red.models import UbicacionIP
from monitor_red.recolector import Conexion

pytestmark = pytest.mark.django_db

LUNES = datetime(2026, 12, 14, 10, 0)
MARTES = datetime(2026, 12, 15, 10, 0)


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


@pytest.fixture
def cliente():
    return APIClient()


def test_historial_vacio(cliente):
    respuesta = cliente.get("/api/historial/")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_historial_mas_reciente_primero(cliente):
    guardar([crear_conexion("code.exe")], LUNES)
    guardar([crear_conexion("chrome.exe")], MARTES)

    datos = cliente.get("/api/historial/").json()

    assert [d["programa"] for d in datos] == ["chrome.exe", "code.exe"]
    assert datos[0]["ip_remota"] == "142.250.0.1"
    assert datos[0]["veces_vista"] == 1


def test_historial_filtra_por_programa(cliente):
    guardar([crear_conexion("chrome.exe"), crear_conexion("Spotify.exe")], LUNES)

    datos = cliente.get("/api/historial/", {"programa": "spotify"}).json()

    assert [d["programa"] for d in datos] == ["Spotify.exe"]


def test_programas_cuenta_destinos(cliente):
    guardar(
        [
            crear_conexion("chrome.exe", "1.1.1.1"),
            crear_conexion("chrome.exe", "8.8.8.8"),
            crear_conexion("code.exe", "1.1.1.1"),
        ],
        LUNES,
    )

    datos = cliente.get("/api/programas/").json()

    assert [(d["programa"], d["destinos"]) for d in datos] == [
        ("chrome.exe", 2),
        ("code.exe", 1),
    ]


def test_activas_usa_el_recolector(cliente, monkeypatch):
    monkeypatch.setattr(
        views, "obtener_conexiones", lambda: [crear_conexion("zoom.exe"), crear_conexion()]
    )

    datos = cliente.get("/api/activas/").json()

    assert [d["programa"] for d in datos] == ["chrome.exe", "zoom.exe"]
    assert datos[0]["estado"] == "ESTABLISHED"


def test_la_api_no_acepta_escribir(cliente):
    respuesta = cliente.post("/api/historial/", {"programa": "x"})

    assert respuesta.status_code == 405


def test_historial_incluye_el_pais(cliente):
    UbicacionIP.objects.create(ip="142.250.0.1", codigo_pais="US", pais="United States")
    guardar([crear_conexion(), crear_conexion("code.exe", "9.9.9.9")], LUNES)

    datos = {d["ip_remota"]: d for d in cliente.get("/api/historial/").json()}

    assert datos["142.250.0.1"]["codigo_pais"] == "US"
    assert datos["9.9.9.9"]["pais"] is None


def test_paises_cuenta_destinos_por_pais(cliente):
    UbicacionIP.objects.create(ip="1.1.1.1", codigo_pais="AU", pais="Australia")
    UbicacionIP.objects.create(ip="8.8.8.8", codigo_pais="US", pais="United States")
    guardar(
        [
            crear_conexion("chrome.exe", "8.8.8.8"),
            crear_conexion("code.exe", "8.8.8.8"),
            crear_conexion("code.exe", "1.1.1.1"),
            crear_conexion("code.exe", "9.9.9.9"),
        ],
        LUNES,
    )

    datos = cliente.get("/api/paises/").json()

    assert datos[0] == {"codigo_pais": "US", "pais": "United States", "destinos": 2}
    assert {"codigo_pais": "", "pais": "Desconocido", "destinos": 1} in datos


def test_activas_en_modo_demo_no_lee_la_pc(cliente, monkeypatch, settings):
    from monitor_red.demo import cargar_demo

    settings.DEMO = True
    cargar_demo()
    monkeypatch.setattr(views, "obtener_conexiones", lambda: pytest.fail("leyó la PC"))

    datos = cliente.get("/api/activas/").json()

    assert len(datos) == 25
    assert all(d["pais"] for d in datos)
