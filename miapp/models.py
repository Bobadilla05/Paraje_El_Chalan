from django.db import models
from django.conf import settings
import uuid
from decimal import Decimal

class ejemplo(models.Model):
    nombre = models.CharField(max_length=200)

    def __str__(self):
        return self.nombre

class empleado(models.Model):
    nombre = models.CharField(max_length=200)
    edad = models.IntegerField()

    def __str__(self):
        return f"{self.nombre} ({self.edad})"

class Resena(models.Model):
    nombre = models.CharField(max_length=60)
    visita = models.CharField(max_length=60, blank=True)
    estrellas = models.PositiveSmallIntegerField(
        choices=[
            (1, '1 estrella'),
            (2, '2 estrellas'),
            (3, '3 estrellas'),
            (4, '4 estrellas'),
            (5, '5 estrellas')
        ]
    )

    comentario = models.TextField(max_length=60)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reseñas'
    )

    def __str__(self):
        return f"{self.nombre} - {self.estrellas}/5"

class TipoEntrada(models.Model):
    nombre = models.CharField(max_length=100, default="Entrada general")
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=Decimal("0.00")
    )
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class CompraTicket(models.Model):
    ESTADOS = [
        ("PENDIENTE", "Pendiente"),
        ("CONFIRMADA", "Confirmada"),
    ]

    folio = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )
    comprador = models.CharField(max_length=100)
    correo = models.EmailField()
    tipo_entrada = models.ForeignKey(
        TipoEntrada,
        on_delete=models.PROTECT,
        related_name="compras"
    )
    fecha_visita = models.DateField()
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default="PENDIENTE"
    )
    fecha_compra = models.DateTimeField(auto_now_add=True)

    # Pago con tarjeta (solo se guarda marca y últimos 4 dígitos;
    # el número completo, la vigencia y el CVV NUNCA se almacenan)
    tarjeta_marca = models.CharField(max_length=20, blank=True)
    tarjeta_ultimos4 = models.CharField(max_length=4, blank=True)

    # Seguimiento de la notificación por correo
    correo_enviado = models.BooleanField(default=False)
    fecha_envio_correo = models.DateTimeField(null=True, blank=True)
    error_correo = models.TextField(blank=True)

    class Meta:
        ordering = ["-fecha_compra"]

    def __str__(self):
        return f"{self.folio} - {self.comprador}"
