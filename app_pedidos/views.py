from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from transbank.common.integration_type import IntegrationType
from transbank.common.options import WebpayOptions
from transbank.webpay.webpay_plus.transaction import Transaction

from app_pedidos.models import Pedido


def _webpay_tx() -> Transaction:
    environment = (
        IntegrationType.LIVE
        if getattr(settings, "WEBPAY_ENVIRONMENT", "INTEGRATION") == "PRODUCTION"
        else IntegrationType.TEST
    )
    options = WebpayOptions(
        commerce_code=settings.WEBPAY_COMMERCE_CODE,
        api_key=settings.WEBPAY_API_KEY,
        integration_type=environment,
    )
    return Transaction(options)


@login_required
def iniciar_pago_webpay(request, pedido_id: int):
    pedido = get_object_or_404(
        Pedido,
        id=pedido_id,
        usuario=request.user,
        estado=Pedido.Estado.PENDIENTE,
    )
    return_url = request.build_absolute_uri(reverse("pagos:retorno_webpay"))

    tx = _webpay_tx()
    respuesta = tx.create(
        buy_order=pedido.codigo_orden,
        session_id=str(request.session.session_key or request.user.id),
        amount=pedido.monto_total,
        return_url=return_url,
    )

    return render(
        request,
        "app_pagos/redirigir_webpay.html",
        {"url": respuesta["url"], "token_ws": respuesta["token"]},
    )


@csrf_exempt
def retorno_webpay(request):
    token_ws = request.POST.get("token_ws") or request.GET.get("token_ws")
    tbk_token = request.POST.get("TBK_TOKEN")
    orden_abortada = request.POST.get("TBK_ORDEN_COMPRA")

    if tbk_token and not token_ws:
        if orden_abortada:
            Pedido.objects.filter(
                codigo_orden=orden_abortada,
                estado=Pedido.Estado.PENDIENTE,
            ).update(estado=Pedido.Estado.ANULADA)
        return render(request, "app_pagos/resultado.html", {"estado": "ANULADA"})

    tx = _webpay_tx()
    resultado = tx.commit(token_ws)

    with transaction.atomic():
        pedido = Pedido.objects.select_for_update().get(codigo_orden=resultado["buy_order"])
        aprobado = resultado.get("status") == "AUTHORIZED" and resultado.get("response_code") == 0

        if aprobado and pedido.estado != Pedido.Estado.PAGADA:
            pedido.estado = Pedido.Estado.PAGADA
            pedido.save(update_fields=["estado"])
        elif not aprobado and pedido.estado == Pedido.Estado.PENDIENTE:
            pedido.estado = Pedido.Estado.FALLIDA
            pedido.save(update_fields=["estado"])

    return render(
        request,
        "app_pagos/resultado.html",
        {"pedido": pedido, "resultado": resultado},
    )