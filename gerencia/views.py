
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from erp.roles import (
    ADMINISTRADOR,
    GERENTE,
    cliente_de,
    roles_requeridos,
    tiene_rol,
)

from inventario.models import MovimientoInventario, OfertaProveedor, Producto
from inventario.services import registrar_compra
from servicios.models import OrdenTrabajo

from . import dss, indicadores
from .forms import DecisionForm


def inicio(request):
    # El cliente no usa el ERP interno: va directo a su portal.
    if cliente_de(request.user) is not None:
        return redirect("mis_vehiculos")

    contexto = {}

    if tiene_rol(request.user, ADMINISTRADOR, GERENTE):
        contexto = {
            "ordenes_abiertas": OrdenTrabajo.objects.filter(
                estado=OrdenTrabajo.ABIERTA
            ).count(),

            "ordenes_por_facturar": OrdenTrabajo.objects.filter(
                estado=OrdenTrabajo.FINALIZADA
            ).count(),

            "num_productos": Producto.objects.count(),
            "num_movimientos": MovimientoInventario.objects.count(),
        }

    return render(request, "inicio.html", contexto)


@roles_requeridos(ADMINISTRADOR, GERENTE)
def panel(request):
    contexto = {
        "ingresos": indicadores.ingresos_por_semana(),
        "stock": indicadores.productos_bajo_minimo(),
    }

    return render(request, "gerencia/panel.html", contexto)


@roles_requeridos(ADMINISTRADOR, GERENTE)
def decision(request):
    form = DecisionForm(request.GET or None)
    resultado = None

    if form.is_bound and form.is_valid():
        d = form.cleaned_data

        resultado = dss.analizar(
            d["producto"],
            d["presupuesto"],
            d["plazo_maximo"],
            d["semanas_cobertura"],
            d["variacion_demanda"]
        )

    return render(
        request,
        "gerencia/decision.html",
        {"form": form, "resultado": resultado}
    )


@roles_requeridos(ADMINISTRADOR, GERENTE)
@require_POST
def ejecutar_decision(request):
    """Convierte la alternativa recomendada en una compra real (vuelve al TPS)."""

    oferta = get_object_or_404(
        OfertaProveedor,
        pk=request.POST.get("oferta")
    )

    try:
        cantidad = int(request.POST.get("cantidad", 0))
        compra = registrar_compra(oferta, cantidad)

    except ValueError as error:
        messages.error(request, f"No se pudo generar la compra. {error}")
        return redirect("gerencia:decision")

    messages.success(
        request,
        f"Compra {compra.pk} generada con {oferta.proveedor}: "
        f"{cantidad} unidades de {oferta.producto.nombre}."
    )

    return redirect("inventario:compras")


