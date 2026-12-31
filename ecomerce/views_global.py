from django.http import Http404
from django.shortcuts import render

from app_productos.models import *
from app_productos.models import Categoria


# Vista para el index global
def index(request):
    categorias = Categoria.objects.all()
    productos_destacados = (
        Producto.objects.filter(destacado=True)
        .prefetch_related('atributos__atributo')[:3]
    )
    return render(request, "index.html", {
        "categorias": categorias,
        "productos_destacados": productos_destacados,
        "tipo_submenu": "categorias",
    })


PAGINAS_INFO = {
    "preguntas-frecuentes": ("Preguntas frecuentes", (
        ("¿Puedo comprar sin crear una cuenta?", "Sí, puedes comprar como invitado completando tus datos de envío."),
        ("¿Cómo se paga?", "Con Webpay de Transbank, en ambiente de prueba."),
        ("¿Se realizan cobros reales?", "No. Es un sitio de demostración. Antes de pagar verás los datos de la tarjeta de prueba."),
        ("¿Cuánto cuesta el envío?", "El envío es gratis."),
        ("¿Cómo veo mi orden?", "Desde el enlace del correo de confirmación."),
    )),
    "terminos": ("Términos y condiciones", (
        ("Naturaleza del sitio", "SmartTech es un proyecto de portafolio. No se venden ni entregan productos reales."),
        ("Precios y productos", "Los precios, el stock y las descripciones son de ejemplo."),
        ("Uso del sitio", "No ingreses datos de tarjetas reales ni información que no quieras compartir."),
    )),
    "privacidad": ("Política de privacidad", (
        ("Qué datos tratamos", "Nombre, correo, teléfono, dirección, RUT si lo ingresas y los demás datos que completes al registrarte. No guardamos datos de tarjetas."),
        ("Para qué los usamos", "Para gestionar tu cuenta y tus pedidos, y enviarte correos relacionados con ellos."),
        ("Servicios que intervienen", "Heroku (alojamiento), Supabase (base de datos e imágenes), Zoho (correo) y Transbank (pago de prueba)."),
        ("Cookies", "Usamos las necesarias para la sesión, el carrito y la seguridad de los formularios."),
        ("Tus derechos", "Puedes pedir acceso, rectificación, supresión, oposición, portabilidad o bloqueo de tus datos escribiendo a smarttech@luisrubiodev.tech."),
        ("Marco legal", "Tratamos tus datos conforme a la Ley 19.628. Desde el 15 de octubre de 2027 regirán además las modificaciones de la Ley 21.719."),
    )),
    "devoluciones": ("Devoluciones y reembolsos", (
        ("Sitio de demostración", "Como no hay cobros ni entregas reales, no se realizan devoluciones ni reembolsos."),
        ("En una tienda real", "Aquí se indicarían los plazos, las condiciones y la forma de solicitarlos, según la normativa del consumidor."),
    )),
    "envios": ("Envíos", (
        ("Costo", "El envío es gratis."),
        ("Despacho", "Es simulado: no se envía ningún producto. Los datos de entrega aparecen en tu correo de compra."),
    )),
}

def info(request, pagina):
    if pagina not in PAGINAS_INFO:
        raise Http404
    titulo, secciones = PAGINAS_INFO[pagina]
    return render(request, "info.html", {
        "titulo": titulo,
        "secciones": secciones,
        "categorias": Categoria.objects.all(),
    })

