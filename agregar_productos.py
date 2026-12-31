
import os

import django

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'ecomerce.settings.production'
)

django.setup()

from app_productos.models import Categoria, Producto

productos = [
    {
        "nombre": "HP Pavilion Desktop",
        "tipo": "pc_escritorio",
        "marca": "HP",
        "modelo": "Pavilion Desktop",
        "precio": 649990,
        "categoria": "PC Escritorio",
        "descripcion": "Computador de escritorio HP Pavilion, ideal para trabajo, estudio y entretenimiento. Ofrece un buen rendimiento para tareas cotidianas y aplicaciones de productividad.",
    },
    {
        "nombre": "Lenovo IdeaCentre 3",
        "tipo": "pc_escritorio",
        "marca": "Lenovo",
        "modelo": "IdeaCentre 3",
        "precio": 549990,
        "categoria": "PC Escritorio",
        "descripcion": "Computador de escritorio Lenovo IdeaCentre 3, diseñado para el hogar y la oficina. Una alternativa práctica para estudiar, trabajar y navegar por internet.",
    },
    {
        "nombre": "Samsung Galaxy Tab S9 FE",
        "tipo": "tablet",
        "marca": "Samsung",
        "modelo": "Galaxy Tab S9 FE",
        "precio": 449990,
        "categoria": "Tablet",
        "descripcion": "Tablet Samsung Galaxy Tab S9 FE con pantalla de alta calidad, diseño moderno y excelente versatilidad para estudiar, trabajar y disfrutar contenido multimedia.",
    },
    {
        "nombre": "Apple iPad (10.ª generación)",
        "tipo": "tablet",
        "marca": "Apple",
        "modelo": "iPad 10.ª generación",
        "precio": 429990,
        "categoria": "Tablet",
        "descripcion": "Apple iPad de décima generación, con diseño moderno y pantalla amplia. Ideal para productividad, entretenimiento, navegación y aplicaciones educativas.",
    },
    {
        "nombre": "Lenovo Tab P12",
        "tipo": "tablet",
        "marca": "Lenovo",
        "modelo": "Tab P12",
        "precio": 329990,
        "categoria": "Tablet",
        "descripcion": "Tablet Lenovo Tab P12 con pantalla amplia, ideal para consumir contenido multimedia, realizar actividades académicas y trabajar cómodamente.",
    },
    {
        "nombre": 'LG OLED C3 55"',
        "tipo": "televisores",
        "marca": "LG",
        "modelo": "OLED C3 55 pulgadas",
        "precio": 1099990,
        "categoria": "Televisor",
        "descripcion": "Televisor LG OLED C3 de 55 pulgadas con tecnología OLED, colores intensos y negros profundos. Una excelente alternativa para disfrutar películas y videojuegos.",
    },
    {
        "nombre": 'TCL C645 55"',
        "tipo": "televisores",
        "marca": "TCL",
        "modelo": "C645 55 pulgadas",
        "precio": 449990,
        "categoria": "Televisor",
        "descripcion": "Televisor TCL C645 de 55 pulgadas con resolución 4K y tecnología QLED. Diseñado para ofrecer una experiencia de entretenimiento envolvente.",
    },
    {
        "nombre": "Lenovo IdeaPad Slim 3",
        "tipo": "notebook",
        "marca": "Lenovo",
        "modelo": "IdeaPad Slim 3",
        "precio": 479990,
        "categoria": "Notebook",
        "descripcion": "Notebook Lenovo IdeaPad Slim 3 con diseño liviano y elegante. Ideal para estudiantes, trabajo de oficina y actividades cotidianas.",
    },
    {
        "nombre": "HP Pavilion 15",
        "tipo": "notebook",
        "marca": "HP",
        "modelo": "Pavilion 15",
        "precio": 629990,
        "categoria": "Notebook",
        "descripcion": "Notebook HP Pavilion 15, diseñado para combinar productividad y entretenimiento. Una alternativa versátil para trabajar, estudiar y navegar.",
    },
    {
        "nombre": "ASUS Vivobook 15",
        "tipo": "notebook",
        "marca": "ASUS",
        "modelo": "Vivobook 15",
        "precio": 529990,
        "categoria": "Notebook",
        "descripcion": "Notebook ASUS Vivobook 15 con diseño moderno y pantalla amplia. Ideal para tareas académicas, productividad y uso diario.",
    },
]


for datos in productos:
    categoria_nombre = datos.pop("categoria")

    try:
        categoria = Categoria.objects.get(nombre__iexact=categoria_nombre)
    except Categoria.DoesNotExist:
        print(f"Categoría no encontrada: {categoria_nombre}")
        continue

    producto, creado = Producto.objects.get_or_create(
        nombre=datos["nombre"],
        defaults={
            **datos,
            "categoria": categoria,
            "stock": 15,
            "imagen": "",
            "en_oferta": False,
            "descuento_porcentaje": 0,
            "destacado": False,
        }
    )

    if creado:
        print(f"Producto agregado: {producto.nombre}")
    else:
        print(f"Ya existía: {producto.nombre}")


print("\nProceso finalizado.")
