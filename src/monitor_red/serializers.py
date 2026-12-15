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
