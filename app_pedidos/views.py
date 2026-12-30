import logging

from django.shortcuts import get_object_or_404, render

from app_pedidos.models import Pedido
from app_productos.models import Categoria

logger = logging.getLogger(__name__)


def detalle_orden(request, codigo_orden):
    pedido = get_object_or_404(Pedido, codigo_orden=codigo_orden)
    return render(
        request,
        "app_pagos/detalle_orden.html",
        {"pedido": pedido, "categorias": Categoria.objects.all()},
    )