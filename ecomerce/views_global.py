from django.shortcuts import render

from app_productos.models import Categoria, Producto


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

