"""Vistas de la API REST. Solo leen datos: quien escribe es 'monitor-red vigilar'."""

from collections import Counter

from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from monitor_red.demo import conexiones_de_ejemplo
from monitor_red.geoip import paises_de
from monitor_red.historial import resumen_por_programa
from monitor_red.models import AlertaProgramaNuevo, ConexionVista
from monitor_red.recolector import obtener_conexiones
from monitor_red.serializers import (
    AlertaSerializer,
    ConexionActivaSerializer,
    ConexionVistaSerializer,
)


class HistorialView(generics.ListAPIView):
    """GET /api/historial/?programa=chrome

    Todos los destinos guardados, del más reciente al más antiguo.
    """

    serializer_class = ConexionVistaSerializer

    def get_queryset(self):
        consulta = ConexionVista.objects.order_by("-ultima_vez")
        programa = self.request.query_params.get("programa")
        if programa:
            consulta = consulta.filter(programa__icontains=programa)
        return consulta

    def get_serializer_context(self):
        contexto = super().get_serializer_context()
        ips = self.get_queryset().values_list("ip_remota", flat=True)
        contexto["paises"] = paises_de(ips)
        return contexto


class ProgramasView(APIView):
    """GET /api/programas/

    Resumen por programa: cuántos destinos distintos tuvo y cuándo se vio por
    última vez. Es lo que usa el gráfico del panel.
    """

    def get(self, request):
        datos = [
            {"programa": programa, "destinos": destinos, "ultima_vez": ultima}
            for programa, destinos, ultima in resumen_por_programa()
        ]
        return Response(datos)


class PaisesView(APIView):
    """GET /api/paises/

    Cuántos destinos del historial hay en cada país. Las IPs que todavía no
    tienen país se cuentan como "Desconocido".
    """

    def get(self, request):
        ips = list(ConexionVista.objects.values_list("ip_remota", flat=True))
        paises = paises_de(ips)
        conteo = Counter()
        for ip in ips:
            ubicacion = paises.get(ip)
            if ubicacion:
                conteo[(ubicacion.codigo_pais, ubicacion.pais)] += 1
            else:
                conteo[("", "Desconocido")] += 1

        datos = [
            {"codigo_pais": codigo, "pais": pais, "destinos": destinos}
            for (codigo, pais), destinos in conteo.most_common()
        ]
        return Response(datos)


class ActivasView(APIView):
    """GET /api/activas/

    Las conexiones abiertas en este momento, leídas con psutil en cada
    petición. El panel la consulta cada pocos segundos para la tabla en vivo.
    El país sale de lo ya guardado: aquí no se consulta internet.
    """

    def get(self, request):
        if settings.DEMO:
            leidas = conexiones_de_ejemplo()
        else:
            leidas = obtener_conexiones()
        conexiones = sorted(leidas, key=lambda c: c.programa.lower())
        contexto = {"paises": paises_de(c.ip_remota for c in conexiones)}
        return Response(
            ConexionActivaSerializer(conexiones, many=True, context=contexto).data
        )


class AlertasView(generics.ListAPIView):
    """GET /api/alertas/?pendientes=1

    Programas que se conectaron por primera vez. Con ?pendientes=1 solo las
    que todavía no se marcaron como vistas.
    """

    serializer_class = AlertaSerializer

    def get_queryset(self):
        consulta = AlertaProgramaNuevo.objects.all()
        if self.request.query_params.get("pendientes") == "1":
            consulta = consulta.filter(vista=False)
        return consulta


@api_view(["POST"])
def marcar_alerta_vista(request, pk):
    """POST /api/alertas/<id>/vista/"""
    alerta = get_object_or_404(AlertaProgramaNuevo, pk=pk)
    alerta.vista = True
    alerta.save(update_fields=["vista"])
    return Response(AlertaSerializer(alerta).data)


@api_view(["POST"])
def marcar_todas_vistas(request):
    """POST /api/alertas/vistas/ — marca todas como vistas."""
    cantidad = AlertaProgramaNuevo.objects.filter(vista=False).update(vista=True)
    return Response({"marcadas": cantidad})
