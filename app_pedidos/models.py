import uuid

from django.conf import settings
from django.db import models


def generar_codigo():
    return uuid.uuid4().hex[:26]


class Pedido(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        PAGADA = "PAGADA", "Pagada"
        ANULADA = "ANULADA", "Anulada"
        FALLIDA = "FALLIDA", "Fallida"

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True)
    codigo_orden = models.CharField(max_length=26, unique=True, default=generar_codigo, editable=False)
    monto_total = models.PositiveIntegerField(default=0)
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PENDIENTE)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    correo = models.EmailField()
    telefono = models.CharField(max_length=15)
    rut = models.CharField(max_length=12, blank=True)
    direccion = models.CharField(max_length=255)
    comuna = models.CharField(max_length=100)
    ciudad = models.CharField(max_length=100)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pedido {self.codigo_orden} - {self.correo}"


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, related_name="items", on_delete=models.CASCADE)
    producto = models.ForeignKey("app_productos.Producto", on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField()
    precio = models.PositiveIntegerField()

    @property
    def subtotal(self):
        return self.precio * self.cantidad
