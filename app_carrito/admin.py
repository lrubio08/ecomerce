from django.contrib import admin

from app_carrito.models import *
from app_pedidos.models import *


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("codigo_orden", "correo", "monto_total", "estado", "creado_en")
    inlines = (ItemPedidoInline,)
