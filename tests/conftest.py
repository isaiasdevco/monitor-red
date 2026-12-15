import pytest


@pytest.fixture(autouse=True)
def sin_internet_por_defecto(monkeypatch):
    """Ninguna prueba consulta ip-api.com de verdad."""
    monkeypatch.setenv("MONITOR_RED_SIN_PAIS", "1")
