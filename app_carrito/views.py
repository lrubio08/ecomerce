from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from app_productos.models import Categoria, Producto

from .models import ItemCarrito
from .services import obtener_o_crear_carrito


def ver_carrito(request):
    carrito = obtener_o_crear_carrito(request)
    items = carrito.items.select_related("productos")
    return render(
        request,
        "app_carrito/detalle.html",
        {"carrito": carrito, "items": items, "categorias": Categoria.objects.all()}
    )


@require_POST
def agregar_al_carrito(request, producto_id: int):
    producto = get_object_or_404(Producto, id=producto_id)
    try:
        cantidad = int(request.POST.get("cantidad", 1))
    except (TypeError, ValueError):
        cantidad = 1

    if cantidad < 1:
        messages.error(request, "La cantidad debe ser al menos 1.")
        return redirect("carrito:ver_carrito")

    if producto.stock < 1:
        messages.error(request, f"{producto.nombre} no tiene stock disponible.")
        return redirect("carrito:ver_carrito")

    carrito = obtener_o_crear_carrito(request)
    item, creado = ItemCarrito.objects.get_or_create(
        carrito=carrito,
        productos=producto,
        defaults={"cantidad": min(cantidad, producto.stock)},
    )

    if not creado:
        nueva_cantidad = min(item.cantidad + cantidad, producto.stock)
        item.cantidad = nueva_cantidad
        item.save(update_fields=["cantidad"])

    messages.success(request, f"Se agregó {producto.nombre} al carrito.")
    return redirect("carrito:ver_carrito")


@require_POST
def actualizar_cantidad(request, item_id: int):
    carrito = obtener_o_crear_carrito(request)
    item = get_object_or_404(ItemCarrito, id=item_id, carrito=carrito)

    try:
        cantidad = int(request.POST.get("cantidad", 1))
    except (TypeError, ValueError):
        messages.error(request, "Cantidad inválida.")
        return redirect("carrito:ver_carrito")

    if cantidad <= 0:
        item.delete()
        messages.info(request, "Producto eliminado del carrito.")
        return redirect("carrito:ver_carrito")

    if item.productos.stock < 1:
        item.delete()
        messages.error(request, f"{item.producto.nombre} quedó sin stock.")
        return redirect("carrito:ver_carrito")

    item.cantidad = min(cantidad, item.productos.stock)
    item.save(update_fields=["cantidad"])
    messages.success(request, "Cantidad actualizada.")
    return redirect("carrito:ver_carrito")


@require_POST
def eliminar_item(request, item_id: int):
    carrito = obtener_o_crear_carrito(request)
    item = get_object_or_404(ItemCarrito, id=item_id, carrito=carrito)
    item.delete()
    messages.info(request, "Producto eliminado del carrito.")
    return redirect("carrito:ver_carrito")

# Create your views here.
