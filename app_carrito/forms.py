from django import forms

from app_pedidos.models import *


class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ["nombre", "apellido", "correo", "telefono", "rut", "direccion", "comuna", "ciudad"]
        labels = {"rut": "RUT (opcional)", "direccion": "Dirección", "telefono": "Teléfono"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.widget.attrs["class"] = "form-control"