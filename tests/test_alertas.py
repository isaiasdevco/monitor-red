from datetime import datetime

import pytest
from rest_framework.test import APIClient

from monitor_red.alertas import crear_alertas, programas_conocidos
from monitor_red.historial import guardar
from monitor_red.models import AlertaProgramaNuevo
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


def revisar(conexiones, ahora):
    """Hace lo mismo que una vuelta de 'monitor-red vigilar'."""
    conocidos = programas_conocidos()
    nuevas = guardar(conexiones, ahora)
    return crear_alertas(nuevas, conocidos)


def test_la_primera_revision_no_avisa():
    alertas = revisar([crear_conexion(), crear_conexion("code.exe")], LUNES)

    assert alertas == []


def test_avisa_cuando_aparece_un_programa_nuevo():
    revisar([crear_conexion()], LUNES)

    alertas = revisar([crear_conexion(), crear_conexion("raro.exe", "45.1.2.3")], MARTES)

    assert [a.programa for a in alertas] == ["raro.exe"]
    assert alertas[0].ip_remota == "45.1.2.3"
    assert alertas[0].creada == MARTES
    assert not alertas[0].vista


def test_destino_nuevo_de_programa_conocido_no_avisa():
    revisar([crear_conexion()], LUNES)

    assert revisar([crear_conexion(ip="8.8.8.8")], MARTES) == []


def test_una_sola_alerta_aunque_tenga_varios_destinos():
    revisar([crear_conexion()], LUNES)

    alertas = revisar(
        [crear_conexion("raro.exe", "1.1.1.1"), crear_conexion("raro.exe", "8.8.8.8")],
        MARTES,
    )

    assert len(alertas) == 1


def test_api_lista_y_marca_alertas():
    revisar([crear_conexion()], LUNES)
    revisar([crear_conexion("raro.exe"), crear_conexion("otro.exe")], MARTES)
    cliente = APIClient()

    pendientes = cliente.get("/api/alertas/", {"pendientes": "1"}).json()
    assert {a["programa"] for a in pendientes} == {"raro.exe", "otro.exe"}

    primera = pendientes[0]["id"]
    respuesta = cliente.post(f"/api/alertas/{primera}/vista/")
    assert respuesta.json()["vista"] is True
    assert len(cliente.get("/api/alertas/", {"pendientes": "1"}).json()) == 1

    assert cliente.post("/api/alertas/vistas/").json() == {"marcadas": 1}
    assert cliente.get("/api/alertas/", {"pendientes": "1"}).json() == []
    assert len(cliente.get("/api/alertas/").json()) == 2


def test_marcar_alerta_que_no_existe():
    assert APIClient().post("/api/alertas/999/vista/").status_code == 404


def test_marcar_vista_solo_acepta_post():
    alerta = AlertaProgramaNuevo.objects.create(
        programa="x.exe", ip_remota="1.1.1.1", puerto_remoto=443, creada=LUNES
    )

    assert APIClient().get(f"/api/alertas/{alerta.id}/vista/").status_code == 405
