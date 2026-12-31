"""
URL configuration for ecomerce project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from .views_global import index, info

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='index'),
    path('usuarios/', include('app_usuarios.urls')),
    path('productos/', include('app_productos.urls')),
    path("carrito/", include("app_carrito.urls")),
    path("pagos/", include("app_pagos.urls", namespace="pagos")),
    path("pedidos/", include("app_pedidos.urls", namespace="pedidos")),
    path("info/<slug:pagina>/", info, name="info"),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
