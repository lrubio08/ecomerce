from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from app_carrito.forms import PedidoForm
from app_pedidos.models import ItemPedido, Pedido
from app_productos.models import *

from .models import *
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

def checkout(request):
    carrito = obtener_o_crear_carrito(request)
    items = carrito.items.select_related("productos")

    if not items:
        return redirect("carrito:ver_carrito")

    for item in items:
        if item.cantidad > item.productos.stock:
            messages.error(request, f"No hay stock suficiente de {item.productos.nombre}.")
            return redirect("carrito:ver_carrito")

    pedido = Pedido.objects.filter(pk=request.session.get("pedido_id"), estado=Pedido.Estado.PENDIENTE).first()

    inicial = {}
    if request.user.is_authenticated and not pedido:
        u = request.user
        inicial = {
            "nombre": u.first_name, "apellido": u.last_name, "correo": u.email,
            "telefono": u.telefono, "rut": u.rut, "direccion": u.direccion,
            "comuna": u.comuna, "ciudad": u.ciudad,
        }

    form = PedidoForm(request.POST or None, instance=pedido, initial=inicial)

    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            pedido = form.save(commit=False)
            pedido.usuario = request.user if request.user.is_authenticated else None
            pedido.monto_total = int(carrito.total)
            pedido.save()
            pedido.items.all().delete()
            for item in items:
                ItemPedido.objects.create(
                    pedido=pedido,
                    producto=item.productos,
                    cantidad=item.cantidad,
                    precio=int(item.productos.precio_final if item.productos.en_oferta else item.productos.precio),
                )
                request.session["pedido_id"] = pedido.pk
        return redirect("carrito:resumen")

    return render(request, "app_carrito/checkout.html", {
        "form": form, "carrito": carrito, "categorias": Categoria.objects.all(),
    })

def resumen(request):
    pedido = get_object_or_404(Pedido, pk=request.session.get("pedido_id"), estado=Pedido.Estado.PENDIENTE)
    return render(request, "app_carrito/resumen.html", {
        "pedido": pedido, "categorias": Categoria.objects.all(),
    })
