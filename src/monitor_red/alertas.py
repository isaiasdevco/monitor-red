"""Detecta cuando un programa se conecta a internet por primera vez.

Un programa que nunca había salido a internet y de pronto lo hace puede ser
algo recién instalado, una actualización o algo que no debería estar ahí.
"""

from monitor_red.models import AlertaProgramaNuevo, ConexionVista


def programas_conocidos() -> set[str]:
    """Programas que ya están en el historial."""
    return set(ConexionVista.objects.values_list("programa", flat=True).distinct())


def crear_alertas(
    nuevas: list[ConexionVista], conocidos: set[str]
) -> list[AlertaProgramaNuevo]:
    """Crea una alerta por cada programa de 'nuevas' que no estaba en 'conocidos'.

    'conocidos' se toma ANTES de guardar la revisión. Si el historial estaba
    vacío no se avisa nada: la primera revisión sirve de punto de partida,
    si no saldría una alerta por cada programa abierto.
    """
    if not conocidos:
        return []

    primeras = {}
    for fila in nuevas:
        if fila.programa not in conocidos and fila.programa not in primeras:
            primeras[fila.programa] = fila

    alertas = []
    for programa, fila in primeras.items():
        alerta, creada = AlertaProgramaNuevo.objects.get_or_create(
            programa=programa,
            defaults={
                "ip_remota": fila.ip_remota,
                "puerto_remoto": fila.puerto_remoto,
                "creada": fila.primera_vez,
            },
        )
        if creada:
            alertas.append(alerta)
    return alertas
