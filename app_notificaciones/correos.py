import logging
import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from io import BytesIO

from django.conf import settings
from django.template.loader import render_to_string
from django.urls import reverse
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table

logger = logging.getLogger(__name__)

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
        reverse("pedidos:detalle_orden", args=[pedido.codigo_orden])
        
    )
    try:
        html = render_to_string(
            "app_notificaciones/correo_compra.html",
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

def enviar_correo_recuperacion(usuario, enlace):
    try:
        html = render_to_string("app_notificaciones/correo_recuperacion.html",
                                {"usuario": usuario, "enlace": enlace})
        mensaje = MIMEMultipart("alternative")
        mensaje["Subject"] = "Recupera tu contraseña"
        mensaje["From"] = settings.DEFAULT_FROM_EMAIL
        mensaje["To"] = usuario.email
        mensaje.attach(MIMEText(f"Crea una nueva contraseña en: {enlace}", "plain", "utf-8"))
        mensaje.attach(MIMEText(html, "html", "utf-8"))
        _enviar_smtp(mensaje, [usuario.email])
    except Exception:
        logger.exception("No se pudo enviar la recuperación al usuario %s", usuario.pk)
        

def enviar_correo_bienvenida(request, usuario):
    enlace = request.build_absolute_uri(reverse("login"))
    try:
        html = render_to_string("app_notificaciones/correo_bienvenida.html",
                                {"usuario": usuario, "enlace": enlace})
        mensaje = MIMEMultipart("alternative")
        mensaje["Subject"] = f"Tu cuenta en SmartTech está lista, {usuario.first_name}"
        mensaje["From"] = settings.DEFAULT_FROM_EMAIL
        mensaje["To"] = usuario.email
        mensaje.attach(MIMEText(f"Tu cuenta fue creada. Inicia sesión en: {enlace}", "plain", "utf-8"))
        mensaje.attach(MIMEText(html, "html", "utf-8"))
        _enviar_smtp(mensaje, [usuario.email])
    except Exception:
        logger.exception("No se pudo enviar la bienvenida al usuario %s", usuario.pk)