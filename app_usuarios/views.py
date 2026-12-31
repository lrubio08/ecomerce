from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth import logout as django_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from app_notificaciones.correos import (
    enviar_correo_bienvenida,
    enviar_correo_recuperacion,
)
from app_usuarios.models import Usuarios

from .forms import RecuperarPasswordForm, UsuariosForm


def registro(request):
    if request.method == 'POST':
        form = UsuariosForm(request.POST)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.set_password(form.cleaned_data['password1'])
            usuario.save()
            enviar_correo_bienvenida(request, usuario)
            return redirect(f"{reverse('registro')}?registro_exitoso=1")
    else:
        form = UsuariosForm()
    return render(request, 'app_usuarios/registro.html', {'form': form})

def login_views(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Autenticar al usuario
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
        else:
            messages.error(request, '¡Nombre de usuario o contraseña incorrectos!')
            return render(request, 'app_usuarios/login.html')
        return redirect('index')
    return render(request, 'app_usuarios/login.html')

def correo_recuperacion_password(request):
    if request.method == 'POST':
        form = RecuperarPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"].strip()
            try:
                usuario = Usuarios.objects.filter(email__iexact=email).order_by("-id").first()
            except Usuarios.DoesNotExist:
                form.add_error('email', 'Este correo no está registrado.')
                return render(request, 'app_usuarios/correo_recuperacion_password.html', {'form': form})

            # Generar token y enlace seguro
            token = default_token_generator.make_token(usuario)
            uid = urlsafe_base64_encode(force_bytes(usuario.pk))
            link = request.build_absolute_uri(
                reverse('recuperar_password', kwargs={'uidb64': uid, 'token': token})
            )
            enviar_correo_recuperacion(usuario, link)
            return redirect(f"{reverse('correo_recuperacion_password')}?correo_recuperacion_exitosa=1")
    else:
        form = RecuperarPasswordForm()
    return render(request, 'app_usuarios/correo_recuperacion_password.html', {'form': form})


def recuperar_password(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        usuario = Usuarios.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, Usuarios.DoesNotExist):
        usuario = None

    if usuario is None or not default_token_generator.check_token(usuario, token):
        return render(request, 'app_usuarios/correo_recuperacion_password.html', {
            'form': RecuperarPasswordForm(),
            'error': 'El enlace ha expirado o es inválido. Por favor solicita uno nuevo.'
        })

    errores = []
    if request.method == 'POST':
        nueva = request.POST.get('password1', '')
        if nueva != request.POST.get('password2', ''):
            errores.append('Las contraseñas no coinciden.')
        if not any(c.isupper() for c in nueva):
            errores.append('Falta una letra mayúscula.')
        if not any(c.isdigit() for c in nueva):
            errores.append('Falta un número.')
        if all(c.isalnum() for c in nueva):
            errores.append('Falta un carácter especial.')
        try:
            validate_password(nueva, usuario)
        except ValidationError as e:
            errores.extend(e.messages)

        if not errores:
            usuario.set_password(nueva)
            usuario.save()
            return redirect('login')

    return render(request, 'app_usuarios/recuperar_password.html', {
        'usuario': usuario,
        'errores': errores,
    })


@login_required
def perfil_usuario(request):
    usuario = request.user
    return render(request, 'app_usuarios/perfil_usuario.html', {'usuario': usuario})

@login_required
def actualizar_datos(request):
    usuario = request.user
    if request.method == 'POST':
        form = UsuariosForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save() 
            return redirect('perfil_usuario')
        else:
            print("Errores del formulario:", form.errors)
    else:
        form = UsuariosForm(instance=usuario)    
    context = {
        'form': form,
        'usuario': usuario
    }
    return render(request, 'app_usuarios/actualizar_datos.html', context)

def logout(request):
    django_logout(request)
    return redirect('index')
