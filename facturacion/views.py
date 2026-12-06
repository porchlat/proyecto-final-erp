
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from erp.roles import (
    ADMINISTRADOR,
    GERENTE,
    CAJERO,
    roles_requeridos,
)

from servicios.models import OrdenTrabajo
from servicios.services import OperacionInvalida

from .models import Factura
from .services import facturar, registrar_pago


@roles_requeridos(ADMINISTRADOR, GERENTE, CAJERO)
def facturas(request):
    lista = Factura.objects.select_related(
        "orden__vehiculo__cliente"
    )[:100]

    return render(
        request,
        "facturacion/facturas.html",
        {"facturas": lista}
    )


@roles_requeridos(ADMINISTRADOR, GERENTE, CAJERO)
def factura_detalle(request, pk):
    factura = get_object_or_404(
        Factura.objects.select_related("orden__vehiculo__cliente"),
        pk=pk
    )

    return render(
        request,
        "facturacion/factura_detalle.html",
        {
            "factura": factura,
            "repuestos": factura.orden.repuestos.select_related("producto"),
            "metodos": Factura.METODOS
        }
    )


@roles_requeridos(ADMINISTRADOR, CAJERO)
@require_POST
def facturar_orden(request, orden_pk):
    orden = get_object_or_404(OrdenTrabajo, pk=orden_pk)

    try:
        factura = facturar(orden)

    except OperacionInvalida as error:
        messages.error(request, f"No se pudo facturar. {error}")
        return redirect("servicios:orden_detalle", pk=orden_pk)

    messages.success(
        request,
        f"Factura {factura.numero} emitida por ${factura.total}."
    )

    return redirect("facturacion:factura_detalle", pk=factura.pk)


@roles_requeridos(ADMINISTRADOR, CAJERO)
@require_POST
def pagar(request, pk):
    factura = get_object_or_404(Factura, pk=pk)

    try:
        registrar_pago(
            factura,
            request.POST.get("metodo", "")
        )

    except OperacionInvalida as error:
        messages.error(request, f"Pago no registrado. {error}")

    else:
        messages.success(
            request,
            f"Pago de la factura {factura.numero} registrado ({factura.get_metodo_pago_display()})."
        )

    return redirect("facturacion:factura_detalle", pk=pk)
