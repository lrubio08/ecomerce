import logging
import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from django.conf import settings

#from django.core.mail import send_mail
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from transbank.common.integration_type import IntegrationType
from transbank.common.options import WebpayOptions
from transbank.error.transbank_error import TransbankError
from transbank.webpay.webpay_plus.transaction import Transaction

from app_carrito.views import obtener_o_crear_carrito
from app_pedidos.models import Pedido
from app_productos.models import Categoria, Producto

logger = logging.getLogger(__name__)

from io import BytesIO

#from django.core.mail import EmailMultiAlternatives
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table


def pesos(valor):
    return f"${valor:,}".replace(",", ".")


def generar_pdf(pedido):
    archivo = BytesIO()
    estilos = getSampleStyleSheet()
    productos = [["Producto", "Cantidad", "Subtotal"]]
    for item in pedido.items.all():
        productos.append([item.producto.nombre, item.cantidad, pesos(item.subtotal)])
    productos.append(["", "Total", pesos(pedido.monto_total)])

    despacho = [
        ["Recibe", f"{pedido.nombre} {pedido.apellido}"],
        ["Teléfono", pedido.telefono],
        ["Dirección", pedido.direccion],
        ["Comuna", pedido.comuna],
        ["Ciudad", pedido.ciudad],
    ]

    SimpleDocTemplate(archivo).build([
        Paragraph(f"SmartTech: orden de compra {pedido.id}", estilos["Title"]),
        Table(productos, colWidths=[260, 70, 100]),
        Spacer(1, 20),
        Paragraph("Datos de despacho", estilos["Heading2"]),
        Table(despacho, colWidths=[100, 330]),
        Spacer(1, 20),
        Paragraph("Comprobante de demostración. No es una boleta.", estilos["Italic"]),
    ])
    return archivo.getvalue()


def _webpay_tx():
    ambiente = IntegrationType.LIVE if settings.WEBPAY_ENVIRONMENT == "PRODUCTION" else IntegrationType.TEST
    return Transaction(WebpayOptions(settings.WEBPAY_COMMERCE_CODE, settings.WEBPAY_API_KEY, ambiente))


def _resultado(request, pedido):
    return render(request, "app_pagos/resultado.html",
                {"pedido": pedido, "categorias": Categoria.objects.all()})


@require_POST
def iniciar_pago_webpay(request):
    pedido = get_object_or_404(Pedido, pk=request.session.get("pedido_id"), estado=Pedido.Estado.PENDIENTE)
    respuesta = _webpay_tx().create(
        buy_order=pedido.codigo_orden,
        session_id=request.session.session_key,
        amount=pedido.monto_total,
        return_url=request.build_absolute_uri(reverse("pagos:retorno_webpay")),
    )
    return render(request, "app_pagos/redirigir_webpay.html",
                {"url": respuesta["url"], "token_ws": respuesta["token"]})

#from django.core.mail import EmailMultiAlternatives, get_connection, send_mail
def _enviar_smtp(msg, recipients):
    server = smtplib.SMTP(
        settings.EMAIL_HOST,
        settings.EMAIL_PORT,
        timeout=15
    )

    try:
        server.ehlo()
        server.starttls()
        server.ehlo()

        server.login(
            settings.EMAIL_HOST_USER,
            settings.EMAIL_HOST_PASSWORD
        )

        server.sendmail(
            settings.DEFAULT_FROM_EMAIL,
            recipients,
            msg.as_string()
        )

    finally:
        server.quit()


def enviar_correos_compra(request, pedido):
    enlace = request.build_absolute_uri(
        reverse("pagos:detalle_orden", args=[pedido.codigo_orden])
    )
    try:
        html = render_to_string(
            "app_pagos/correo_compra.html",
            {"pedido": pedido, "enlace": enlace},
        )
        pdf = generar_pdf(pedido)

        # 1) Correo al cliente (texto + HTML + PDF)
        msg_cliente = MIMEMultipart("mixed")
        msg_cliente["Subject"] = f"Confirmación de tu compra, orden {pedido.id}"
        msg_cliente["From"] = settings.DEFAULT_FROM_EMAIL
        msg_cliente["To"] = pedido.correo

        parte_alt = MIMEMultipart("alternative")
        parte_alt.attach(
            MIMEText(f"Recibimos tu pago. Revisa tu orden en: {enlace}", "plain", "utf-8")
        )
        parte_alt.attach(MIMEText(html, "html", "utf-8"))
        msg_cliente.attach(parte_alt)

        adjunto = MIMEApplication(pdf, _subtype="pdf")
        adjunto.add_header("Content-Disposition", "attachment", filename=f"orden_{pedido.id}.pdf")
        msg_cliente.attach(adjunto)

        _enviar_smtp(msg_cliente, [pedido.correo])

        # 2) Correo al administrador
        msg_admin = MIMEText(
            f"Cliente: {pedido.correo}. Total: {pesos(pedido.monto_total)}",
            "plain",
            "utf-8",
        )
        msg_admin["Subject"] = f"Nueva venta, orden {pedido.id}"
        msg_admin["From"] = settings.DEFAULT_FROM_EMAIL
        msg_admin["To"] = settings.EMAIL_HOST_USER

        _enviar_smtp(msg_admin, [settings.EMAIL_HOST_USER])
    except Exception:
        logger.exception("No se pudo enviar el correo del pedido %s", pedido.id)


@csrf_exempt
def retorno_webpay(request):
    datos = request.POST or request.GET
    token_ws = datos.get("token_ws")
    if datos.get("TBK_TOKEN") or not token_ws:
        orden = datos.get("TBK_ORDEN_COMPRA")
        Pedido.objects.filter(codigo_orden=orden, estado=Pedido.Estado.PENDIENTE).update(estado=Pedido.Estado.ANULADA)
        return _resultado(request, Pedido.objects.filter(codigo_orden=orden).first())

    tx = _webpay_tx()
    try:
        respuesta = tx.commit(token_ws)
    except TransbankError:  
        respuesta = tx.status(token_ws)

    aprobado = respuesta.get("status") == "AUTHORIZED" and respuesta.get("response_code") == 0

    recien_pagado = False

    with transaction.atomic():
        pedido = get_object_or_404(Pedido.objects.select_for_update(), codigo_orden=respuesta["buy_order"])
        if pedido.estado == Pedido.Estado.PENDIENTE:
            pedido.estado = Pedido.Estado.PAGADA if aprobado else Pedido.Estado.FALLIDA
            pedido.save(update_fields=["estado"])
            if aprobado:
                recien_pagado = True
                for item in pedido.items.all():
                    Producto.objects.filter(pk=item.producto_id, stock__gte=item.cantidad).update(
                        stock=F("stock") - item.cantidad)
                obtener_o_crear_carrito(request).items.all().delete()

    if recien_pagado:
        enviar_correos_compra(request, pedido)

    return _resultado(request, pedido)

def detalle_orden(request, codigo_orden):
    pedido = get_object_or_404(Pedido, codigo_orden=codigo_orden)
    return render(request, "app_pagos/detalle_orden.html",
                {"pedido": pedido,
                "categorias": Categoria.objects.all()}
                )