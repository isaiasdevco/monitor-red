"""Averigua el país de cada IP remota.

Usa el servicio gratuito de ip-api.com, que no pide clave. Para no abusar del
servicio (permite 15 consultas por minuto en modo lote) cada IP se consulta una
sola vez y el resultado se guarda en la tabla UbicacionIP.

Las IPs privadas (192.168.x.x, 10.x.x.x, ...) no se envían: son de la red local.
Si se define MONITOR_RED_SIN_PAIS=1 no se hace ninguna consulta a internet.
"""

import ipaddress
import json
import os
import urllib.request

from monitor_red.models import UbicacionIP

# Sin lang=es: en espaÃ±ol devuelve nombres largos como
# "Estados Unidos de AmÃ©rica (los)". El panel traduce con el cÃ³digo del paÃ­s.
URL_LOTE = "http://ip-api.com/batch?fields=status,country,countryCode,query"
MAXIMO_POR_LOTE = 100  # límite de ip-api.com
RED_LOCAL = ("", "Red local")


def es_privada(ip: str) -> bool:
    try:
        direccion = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return not direccion.is_global


def consultar_paises(ips: list[str]) -> dict[str, tuple[str, str]]:
    """Pregunta a ip-api.com el país de cada IP. Devuelve {ip: (código, país)}.

    Si no hay internet o el servicio falla devuelve lo que alcanzó a consultar;
    la próxima revisión lo vuelve a intentar.
    """
    resultado = {}
    for inicio in range(0, len(ips), MAXIMO_POR_LOTE):
        lote = ips[inicio : inicio + MAXIMO_POR_LOTE]
        peticion = urllib.request.Request(
            URL_LOTE,
            data=json.dumps(lote).encode(),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(peticion, timeout=5) as respuesta:
                datos = json.load(respuesta)
        except (OSError, ValueError):
            break
        for d in datos:
            if d.get("status") == "success":
                resultado[d["query"]] = (d["countryCode"], d["country"])
    return resultado


def resolver_paises(ips: list[str]) -> int:
    """Guarda el país de las IPs que todavía no se conocen. Devuelve cuántas guardó."""
    conocidas = set(
        UbicacionIP.objects.filter(ip__in=ips).values_list("ip", flat=True)
    )
    pendientes = sorted(set(ips) - conocidas)

    nuevas = {ip: RED_LOCAL for ip in pendientes if es_privada(ip)}
    publicas = [ip for ip in pendientes if ip not in nuevas]
    if publicas and os.environ.get("MONITOR_RED_SIN_PAIS") != "1":
        nuevas.update(consultar_paises(publicas))

    UbicacionIP.objects.bulk_create(
        [UbicacionIP(ip=ip, codigo_pais=c, pais=p) for ip, (c, p) in nuevas.items()],
        ignore_conflicts=True,
    )
    return len(nuevas)


def paises_de(ips) -> dict[str, UbicacionIP]:
    """Busca en la tabla el país de varias IPs de una sola vez (sin internet)."""
    return {u.ip: u for u in UbicacionIP.objects.filter(ip__in=set(ips))}
