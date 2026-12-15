import io
import json

import pytest

from monitor_red import geoip
from monitor_red.models import UbicacionIP

pytestmark = pytest.mark.django_db


class ServicioFalso:
    """Reemplaza urlopen y responde como ip-api.com, contando las consultas."""

    def __init__(self, paises):
        self.paises = paises
        self.consultadas = []

    def __call__(self, peticion, timeout):
        ips = json.loads(peticion.data)
        self.consultadas.extend(ips)
        respuesta = []
        for ip in ips:
            if ip in self.paises:
                codigo, pais = self.paises[ip]
                respuesta.append(
                    {"status": "success", "query": ip, "countryCode": codigo, "country": pais}
                )
            else:
                respuesta.append({"status": "fail", "query": ip})
        return io.BytesIO(json.dumps(respuesta).encode())


@pytest.fixture
def servicio(monkeypatch):
    falso = ServicioFalso({"8.8.8.8": ("US", "United States"), "1.1.1.1": ("AU", "Australia")})
    monkeypatch.setattr(geoip.urllib.request, "urlopen", falso)
    monkeypatch.delenv("MONITOR_RED_SIN_PAIS", raising=False)
    return falso


def test_ips_privadas():
    assert geoip.es_privada("192.168.1.1")
    assert geoip.es_privada("10.0.0.5")
    assert geoip.es_privada("fe80::1")
    assert not geoip.es_privada("8.8.8.8")


def test_resuelve_y_guarda_el_pais(servicio):
    guardadas = geoip.resolver_paises(["8.8.8.8", "1.1.1.1"])

    assert guardadas == 2
    assert UbicacionIP.objects.get(ip="8.8.8.8").codigo_pais == "US"
    assert geoip.paises_de(["1.1.1.1"])["1.1.1.1"].pais == "Australia"


def test_no_vuelve_a_consultar_ips_conocidas(servicio):
    geoip.resolver_paises(["8.8.8.8"])
    geoip.resolver_paises(["8.8.8.8", "1.1.1.1"])

    assert servicio.consultadas == ["8.8.8.8", "1.1.1.1"]


def test_ips_privadas_no_salen_a_internet(servicio):
    geoip.resolver_paises(["192.168.1.1"])

    assert servicio.consultadas == []
    assert UbicacionIP.objects.get(ip="192.168.1.1").pais == "Red local"


def test_si_el_servicio_falla_no_guarda_nada(monkeypatch):
    def sin_internet(peticion, timeout):
        raise OSError("sin conexión")

    monkeypatch.setattr(geoip.urllib.request, "urlopen", sin_internet)

    assert geoip.resolver_paises(["8.8.8.8"]) == 0
    assert not UbicacionIP.objects.exists()


def test_se_puede_desactivar(servicio, monkeypatch):
    monkeypatch.setenv("MONITOR_RED_SIN_PAIS", "1")

    geoip.resolver_paises(["8.8.8.8"])

    assert servicio.consultadas == []


def test_lotes_de_cien(servicio):
    ips = [f"20.0.{i // 256}.{i % 256}" for i in range(250)]

    geoip.consultar_paises(ips)

    assert len(servicio.consultadas) == 250
