# SmartTech

Tienda en línea de tecnología desarrollada con Django. Es un proyecto de portafolio: **no se venden productos ni se realizan cobros reales**.

**Demo:** https://smarttech.luisrubiodev.tech

## Vista del Home

![Home de SmartTech](static/img/Home.png)

## Funcionalidades

- Catálogo por categorías, con buscador, ofertas y productos destacados
- Filtros generados a partir de los atributos de cada producto
- Carrito de compras y compra como invitado o con cuenta
- Pago con Webpay Plus (ambiente de integración)
- Correo de confirmación con el detalle de la orden en PDF
- Registro, inicio de sesión y recuperación de contraseña
- Gestión de productos, categorías y pedidos desde Django Admin

## Tecnologías

- **Backend:** Python 3.13 y Django 5.1
- **Frontend:** plantillas de Django y Bootstrap
- **Base de datos:** PostgreSQL en Supabase (SQLite en desarrollo)
- **Imágenes:** Supabase Storage
- **Despliegue:** Heroku
- **Pagos y correo:** Transbank Webpay y Zoho SMTP

## Datos de prueba para comprar

| Dato | Valor |
|---|---|
| Tarjeta VISA | 4051 8856 0044 6623 |
| CVV | 123 |
| Vencimiento | Cualquier fecha futura |
| RUT | 11.111.111-1 |
| Clave | 123 |

## Decisiones del proyecto

- Se puede comprar sin registrarse, para no poner trabas a la compra.
- El stock se descuenta solo cuando Webpay aprueba el pago.
- Cada pedido guarda el precio al momento de comprar.
- Las imágenes se guardan fuera del servidor, porque el disco de Heroku es temporal.

## Instalación local

```bash
git clone https://github.com/lrubio08/ecomerce.git
cd ecomerce
python -m venv nuevo_entorno
nuevo_entorno\Scripts\activate      # Linux/macOS: source nuevo_entorno/bin/activate
pip install -r requirements.txt
```

Crea un archivo `.env` en la raíz:

```
SECRET_KEY=una-clave-larga-y-aleatoria
EMAIL_HOST_PASSWORD=clave-de-tu-correo
WEBPAY_COMMERCE_CODE=codigo-de-comercio-de-integracion
WEBPAY_API_KEY=llave-de-integracion
```

Las credenciales de integración están en [Transbank Developers](https://www.transbankdevelopers.cl). El envío de correos usa Zoho; para otro proveedor, cambia la configuración en `ecomerce/settings/base.py`.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Estructura

```
app_carrito/          Carrito y datos de compra
app_notificaciones/   Correos y PDF
app_pagos/            Webpay
app_pedidos/          Pedidos
app_productos/        Catálogo y filtros
app_usuarios/         Cuentas de usuario
ecomerce/             Configuración del proyecto
templates/ static/    Plantillas y archivos compartidos
```

## Autor

**Luis Rubio**, desarrollador Full Stack. [luisrubiodev.tech](https://luisrubiodev.tech)