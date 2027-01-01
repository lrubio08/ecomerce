
from django.conf import settings
from django.db import models


class Carrito(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    session_key = models.CharField(max_length=40, blank=True, db_index=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    @property
    def total(self):
        return sum(item.subtotal for item in self.items.select_related("productos"))

class ItemCarrito(models.Model):
    carrito = models.ForeignKey(Carrito, related_name="items", on_delete=models.CASCADE)
    productos = models.ForeignKey("app_productos.Producto", on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("carrito", "productos")

    @property
    def subtotal(self):
        if self.productos.en_oferta:
            precio = self.productos.precio_final
        else:
            precio = self.productos.precio

        return precio * self.cantidad


