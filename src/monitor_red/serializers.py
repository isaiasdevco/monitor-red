from rest_framework import serializers

from monitor_red.models import ConexionVista


class ConexionVistaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConexionVista
        fields = [
            "id",
            "programa",
            "protocolo",
            "ip_remota",
            "puerto_remoto",
            "primera_vez",
            "ultima_vez",
            "veces_vista",
        ]


class ConexionActivaSerializer(serializers.Serializer):
    """Convierte una Conexion del recolector (no es un modelo, viene de psutil)."""

    pid = serializers.IntegerField(allow_null=True)
    programa = serializers.CharField()
    protocolo = serializers.CharField()
    ip_local = serializers.CharField()
    puerto_local = serializers.IntegerField()
    ip_remota = serializers.CharField()
    puerto_remoto = serializers.IntegerField()
    estado = serializers.CharField()
