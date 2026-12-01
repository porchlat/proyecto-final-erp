from django import forms

from erp.estilos import BootstrapMixin

from .models import OfertaProveedor, Producto


class ProductoForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Producto
        fields = ["codigo", "nombre", "precio_venta", "stock", "stock_minimo"]


class CompraForm(BootstrapMixin, forms.Form):
    oferta = forms.ModelChoiceField(
        queryset=OfertaProveedor.objects.select_related("proveedor", "producto"),
        label="Proveedor y producto",
    )
    cantidad = forms.IntegerField(min_value=1)
