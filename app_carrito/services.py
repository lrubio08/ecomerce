from .models import Carrito


def obtener_o_crear_carrito(request) -> Carrito:
    if request.user.is_authenticated:
        carrito = Carrito.objects.filter(usuario=request.user).first()
        if carrito:
            return carrito
        if request.session.session_key:
            carrito_sesion = Carrito.objects.filter(
                session_key=request.session.session_key,
                usuario__isnull=True,
            ).first()
            if carrito_sesion:
                carrito_sesion.usuario = request.user
                carrito_sesion.save(update_fields=["usuario"])
                return carrito_sesion

        return Carrito.objects.create(usuario=request.user)

    if not request.session.session_key:
        request.session.create()

    session_key = request.session.session_key
    carrito = Carrito.objects.filter(session_key=session_key, usuario__isnull=True).first()
    if carrito:
        return carrito

    return Carrito.objects.create(session_key=session_key)