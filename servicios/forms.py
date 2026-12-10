from django import forms

from erp.estilos import BootstrapMixin
from inventario.models import Producto

from .models import Cliente, Mecanico, Vehiculo


class ClienteForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ["identificacion", "nombre", "telefono"]


class VehiculoForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Vehiculo
        fields = ["placa", "marca", "modelo", "anio", "cliente"]

    def clean_placa(self):
        return self.cleaned_data["placa"].upper().replace(" ", "")


class MecanicoForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Mecanico
        fields = ["nombre", "especialidad", "activo"]
        labels = {"activo": "Activo (puede recibir órdenes nuevas)"}
        help_texts = {"activo": "Desactívalo si el mecánico ya no trabaja en el taller; sus órdenes anteriores se conservan."}


class OrdenForm(BootstrapMixin, forms.Form):
    vehiculo = forms.ModelChoiceField(queryset=Vehiculo.objects.select_related("cliente"), label="Vehículo")
    mecanico = forms.ModelChoiceField(
        queryset=Mecanico.objects.filter(activo=True), required=False, label="Mecánico asignado"
    )
    descripcion = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), label="Trabajo solicitado")


class RepuestoForm(BootstrapMixin, forms.Form):
    producto = forms.ModelChoiceField(
        queryset=Producto.objects.all(), label="Repuesto", empty_label="Elige el repuesto…"
    )
    cantidad = forms.IntegerField(min_value=1, widget=forms.NumberInput(attrs={"placeholder": "Cantidad"}))


class FinalizarForm(BootstrapMixin, forms.Form):
    mano_obra = forms.DecimalField(min_value=0, decimal_places=2, label="Mano de obra ($)")


class AsignarMecanicoForm(BootstrapMixin, forms.Form):
    mecanico = forms.ModelChoiceField(
        queryset=Mecanico.objects.filter(activo=True),
        label="Mecánico asignado",
        empty_label="Seleccione un mecánico",
        required=True
    )
