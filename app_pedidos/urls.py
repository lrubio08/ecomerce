from django.urls import path

from . import views

app_name = "pedidos"

urlpatterns = [
    path("orden/<str:codigo_orden>/", views.detalle_orden, name="detalle_orden"),
]