
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from erp.roles import (
    ADMINISTRADOR,
    GERENTE,
    MECANICO,
    BODEGUERO,
    roles_requeridos,
)

from .forms import CompraForm, ProductoForm
from .models import Compra, MovimientoInventario, Producto
from .services import registrar_compra


@roles_requeridos(ADMINISTRADOR, GERENTE, MECANICO, BODEGUERO)
def productos(request):
    return render(
        request,
        "inventario/productos.html",
        {"productos": Producto.objects.all()}
    )


@roles_requeridos(ADMINISTRADOR, BODEGUERO)
def producto_nuevo(request):
    form = ProductoForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            producto = form.save()
            messages.success(request, f"Repuesto {producto.codigo} creado.")
            return redirect("inventario:productos")

        messages.error(request, "Revisa los campos marcados.")

    return render(
        request,
        "form.html",
        {"form": form, "titulo": "Nuevo repuesto"}
    )


@roles_requeridos(ADMINISTRADOR, GERENTE, BODEGUERO)
def producto_detalle(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    movimientos = MovimientoInventario.objects.filter(
        producto=producto
    ).select_related("repuesto_usado", "compra")

    return render(
        request,
        "inventario/producto_detalle.html",
        {"producto": producto, "movimientos": movimientos}
    )


@roles_requeridos(ADMINISTRADOR, GERENTE, BODEGUERO)
def movimientos(request):
    lista = MovimientoInventario.objects.select_related(
        "producto", "repuesto_usado", "compra"
    )[:100]

    return render(
        request,
        "inventario/movimientos.html",
        {"movimientos": lista}
    )


@roles_requeridos(ADMINISTRADOR, GERENTE, BODEGUERO)
def compras(request):
    lista = Compra.objects.select_related(
        "oferta__proveedor", "oferta__producto"
    )

    return render(
        request,
        "inventario/compras.html",
        {"compras": lista}
    )


@roles_requeridos(ADMINISTRADOR, GERENTE)
def compra_nueva(request):
    form = CompraForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            try:
                compra = registrar_compra(
                    form.cleaned_data["oferta"],
                    form.cleaned_data["cantidad"]
                )

            except ValueError as error:
                messages.error(request, str(error))

            else:
                messages.success(
                    request,
                    f"Compra {compra.pk} registrada: entraron {compra.cantidad} unidades "
                    f"de {compra.oferta.producto.nombre}."
                )

                return redirect("inventario:compras")

        else:
            messages.error(request, "Revisa los campos marcados.")

    return render(
        request,
        "form.html",
        {"form": form, "titulo": "Registrar compra a proveedor"}
    )
