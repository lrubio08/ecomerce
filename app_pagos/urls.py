from django.urls import path

from . import views

app_name = "pagos"

urlpatterns = [
    path("iniciar/", views.iniciar_pago_webpay, name="iniciar_webpay"),
    path("retorno/", views.retorno_webpay, name="retorno_webpay"),
]