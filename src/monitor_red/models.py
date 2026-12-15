"""Modelos de la base de datos donde se guarda el historial."""

from django.db import models


class ConexionVista(models.Model):
    """Un destino al que se conectó un programa.

    En vez de guardar una fila cada vez que se revisa, se guarda una sola fila
    por programa + destino y se actualiza cuándo se vio por última vez y
    cuántas veces apareció. Así la base de datos no crece sin control.
    """

    programa = models.CharField(max_length=255, db_index=True)
    protocolo = models.CharField(max_length=10)
    ip_remota = models.CharField(max_length=45)
    puerto_remoto = models.PositiveIntegerField()
    primera_vez = models.DateTimeField()
    ultima_vez = models.DateTimeField()
    veces_vista = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "conexiones_vistas"
        constraints = [
            models.UniqueConstraint(
                fields=["programa", "protocolo", "ip_remota", "puerto_remoto"],
                name="conexion_unica",
            )
        ]
        ordering = ["-ultima_vez"]

    def __str__(self) -> str:
        return f"{self.programa} -> {self.ip_remota}:{self.puerto_remoto}"


class UbicacionIP(models.Model):
    """País de una IP, guardado para no volver a consultarlo.

    Las IPs de un mismo servicio (Google, Microsoft...) casi no cambian de país,
    así que basta con preguntarlo una sola vez.
    """

    ip = models.CharField(max_length=45, unique=True)
    codigo_pais = models.CharField(max_length=2, blank=True)
    pais = models.CharField(max_length=100)
    consultada = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ubicaciones_ip"

    def __str__(self) -> str:
        return f"{self.ip} ({self.pais})"


class AlertaProgramaNuevo(models.Model):
    """Aviso de que un programa se conectó a internet por primera vez."""

    programa = models.CharField(max_length=255, unique=True)
    ip_remota = models.CharField(max_length=45)
    puerto_remoto = models.PositiveIntegerField()
    creada = models.DateTimeField()
    vista = models.BooleanField(default=False)

    class Meta:
        db_table = "alertas_programa_nuevo"
        ordering = ["-creada"]

    def __str__(self) -> str:
        return f"Programa nuevo: {self.programa}"
