from django import forms

from erp.estilos import BootstrapMixin

from inventario.models import Producto


class DecisionForm(BootstrapMixin, forms.Form):
    producto = forms.ModelChoiceField(queryset=Producto.objects.all(), label="Repuesto a reabastecer")
    presupuesto = forms.DecimalField(min_value=0, initial=100, label="Presupuesto disponible ($)")
    plazo_maximo = forms.IntegerField(min_value=1, initial=7, label="Plazo máximo de entrega (días)")
    semanas_cobertura = forms.IntegerField(
        min_value=1, max_value=12, initial=2, label="Semanas de consumo a cubrir"
    )
    variacion_demanda = forms.IntegerField(
        min_value=-90, max_value=300, initial=20, label="Supuesto: variación del consumo (%)"
    )
