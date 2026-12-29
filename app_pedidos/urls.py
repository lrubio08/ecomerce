from django.urls import path

from . import views

app_name = "pedidos"

urlpatterns = [
    path("iniciar/", views.iniciar_pago_webpay, name="iniciar_webpay"),
    path("retorno/", views.retorno_webpay, name="retorno_webpay"),
    #path("<str:codigo_orden>/", views.detalle_orden, name="detalle_orden"),
    path("orden/<str:codigo_orden>/", views.detalle_orden, name="detalle_orden"),
]