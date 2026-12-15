from collections import namedtuple
import socket

import psutil

from monitor_red import recolector

Direccion = namedtuple("Direccion", "ip port")
ConexionPsutil = namedtuple("ConexionPsutil", "fd family type laddr raddr status pid")


def test_ignora_conexiones_sin_direccion_remota(monkeypatch):
    falsas = [
        ConexionPsutil(1, 2, socket.SOCK_STREAM, Direccion("0.0.0.0", 80), (), "LISTEN", 4),
        ConexionPsutil(
            2, 2, socket.SOCK_STREAM,
            Direccion("192.168.1.10", 50000), Direccion("1.1.1.1", 443),
            "ESTABLISHED", 200,
        ),
    ]
    monkeypatch.setattr(psutil, "net_connections", lambda kind: falsas)
    monkeypatch.setattr(recolector, "nombre_del_proceso", lambda pid: "prueba.exe")

    conexiones = recolector.obtener_conexiones()

    assert len(conexiones) == 1
    assert conexiones[0].ip_remota == "1.1.1.1"
    assert conexiones[0].protocolo == "TCP"
    assert conexiones[0].programa == "prueba.exe"


def test_pid_cero_es_el_sistema():
    assert recolector.nombre_del_proceso(0) == "Sistema"


def test_proceso_inexistente(monkeypatch):
    def lanzar(pid):
        raise psutil.NoSuchProcess(pid)

    monkeypatch.setattr(psutil, "Process", lanzar)

    assert recolector.nombre_del_proceso(99999) == "Proceso terminado"


def test_ignora_conexiones_locales(monkeypatch):
    falsas = [
        ConexionPsutil(
            1, 2, socket.SOCK_STREAM,
            Direccion("127.0.0.1", 50000), Direccion("127.0.0.1", 8080),
            "ESTABLISHED", 200,
        ),
    ]
    monkeypatch.setattr(psutil, "net_connections", lambda kind: falsas)
    monkeypatch.setattr(recolector, "nombre_del_proceso", lambda pid: "prueba.exe")

    assert recolector.obtener_conexiones() == []
    assert len(recolector.obtener_conexiones(incluir_locales=True)) == 1


def test_es_local():
    assert recolector.es_local("127.0.0.1")
    assert recolector.es_local("::1")
    assert not recolector.es_local("8.8.8.8")
