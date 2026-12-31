import logging

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from transbank.common.integration_type import IntegrationType
from transbank.common.options import WebpayOptions
from transbank.error.transbank_error import TransbankError
from transbank.webpay.webpay_plus.transaction import Transaction

from app_carrito.views import obtener_o_crear_carrito
from app_notificaciones.correos import enviar_correos_compra
from app_pedidos.models import Pedido
from app_productos.models import Categoria, Producto

logger = logging.getLogger(__name__)


def _webpay_tx():
    ambiente = (
        IntegrationType.LIVE
        if settings.WEBPAY_ENVIRONMENT == "PRODUCTION"
        else IntegrationType.TEST
    )
    return Transaction(
        WebpayOptions(
            settings.WEBPAY_COMMERCE_CODE,
            settings.WEBPAY_API_KEY,
            ambiente,
        )
    )


def _resultado(request, pedido):
    return render(
        request,
        "app_pagos/resultado.html",
        {"pedido": pedido, "categorias": Categoria.objects.all()},
    )


@require_POST
def iniciar_pago_webpay(request):
    pedido = get_object_or_404(
        Pedido,
        pk=request.session.get("pedido_id"),
        estado=Pedido.Estado.PENDIENTE,
    )
    respuesta = _webpay_tx().create(
        buy_order=pedido.codigo_orden,
        session_id=request.session.session_key,
        amount=pedido.monto_total,
        return_url=request.build_absolute_uri(reverse("pagos:retorno_webpay")),
    )
    return render(
        request,
        "app_pagos/redirigir_webpay.html",
        {"url": respuesta["url"], "token_ws": respuesta["token"]},
    )


@csrf_exempt
def retorno_webpay(request):
    datos = request.POST or request.GET
    token_ws = datos.get("token_ws")
    if datos.get("TBK_TOKEN") or not token_ws:
        orden = datos.get("TBK_ORDEN_COMPRA")
        Pedido.objects.filter(
            codigo_orden=orden, estado=Pedido.Estado.PENDIENTE
        ).update(estado=Pedido.Estado.ANULADA)
        return _resultado(request, Pedido.objects.filter(codigo_orden=orden).first())

    tx = _webpay_tx()
    try:
        respuesta = tx.commit(token_ws)
    except TransbankError:
        respuesta = tx.status(token_ws)

    aprobado = (
        respuesta.get("status") == "AUTHORIZED"
        and respuesta.get("response_code") == 0
    )

    recien_pagado = False

    with transaction.atomic():
        pedido = get_object_or_404(
            Pedido.objects.select_for_update(),
            codigo_orden=respuesta["buy_order"],
        )
        if pedido.estado == Pedido.Estado.PENDIENTE:
            pedido.estado = Pedido.Estado.PAGADA if aprobado else Pedido.Estado.FALLIDA
            pedido.save(update_fields=["estado"])
            if aprobado:
                recien_pagado = True
                for item in pedido.items.all():
                    Producto.objects.filter(
                        pk=item.producto_id, stock__gte=item.cantidad
                    ).update(stock=F("stock") - item.cantidad)
                obtener_o_crear_carrito(request).items.all().delete()

    if recien_pagado:
        enviar_correos_compra(request, pedido)

    return _resultado(request, pedido)