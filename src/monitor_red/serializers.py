from rest_framework import serializers

from monitor_red.models import AlertaProgramaNuevo, ConexionVista


class ConPaisMixin(serializers.Serializer):
    """Agrega el país de la IP remota.

    La vista pasa en el contexto un diccionario {ip: UbicacionIP} cargado con
    una sola consulta, para no hacer una consulta por cada fila.
    """

    codigo_pais = serializers.SerializerMethodField()
    pais = serializers.SerializerMethodField()

    def _ubicacion(self, obj):
        return self.context.get("paises", {}).get(obj.ip_remota)

    def get_codigo_pais(self, obj):
        ubicacion = self._ubicacion(obj)
        return ubicacion.codigo_pais if ubicacion else None

    def get_pais(self, obj):
        ubicacion = self._ubicacion(obj)
        return ubicacion.pais if ubicacion else None


class ConexionVistaSerializer(ConPaisMixin, serializers.ModelSerializer):
    class Meta:
        model = ConexionVista
        fields = [
            "id",
            "programa",
            "protocolo",
            "ip_remota",
            "puerto_remoto",
            "codigo_pais",
            "pais",
            "primera_vez",
            "ultima_vez",
            "veces_vista",
        ]


class ConexionActivaSerializer(ConPaisMixin):
    """Convierte una Conexion del recolector (no es un modelo, viene de psutil)."""

    pid = serializers.IntegerField(allow_null=True)
    programa = serializers.CharField()
    protocolo = serializers.CharField()
    ip_local = serializers.CharField()
    puerto_local = serializers.IntegerField()
    ip_remota = serializers.CharField()
    puerto_remoto = serializers.IntegerField()
    estado = serializers.CharField()


class AlertaSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertaProgramaNuevo
        fields = ["id", "programa", "ip_remota", "puerto_remoto", "creada", "vista"]
