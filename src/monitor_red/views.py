"""Vistas de la API REST. Solo leen datos: quien escribe es 'monitor-red vigilar'."""

from rest_framework import generics

from monitor_red.models import ConexionVista
from monitor_red.serializers import ConexionVistaSerializer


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
