"""Reglas del módulo financiero: facturar una orden finalizada y registrar su pago."""
from decimal import ROUND_HALF_UP, Decimal

from django.utils import timezone

from servicios.models import OrdenTrabajo
from servicios.services import OperacionInvalida

from .models import IVA, Factura

CENTAVOS = Decimal("0.01")


def siguiente_numero():
    return f"001-001-{Factura.objects.count() + 1:09d}"


def facturar(orden, fecha=None):
    if orden.estado == OrdenTrabajo.FACTURADA:
        raise OperacionInvalida(f"La OT {orden.pk} ya fue facturada.")
    if orden.estado != OrdenTrabajo.FINALIZADA:
        raise OperacionInvalida(f"La OT {orden.pk} debe estar finalizada antes de facturarse.")
    repuestos = orden.costo_repuestos
    subtotal = repuestos + orden.mano_obra
    iva = (subtotal * IVA).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
    factura = Factura.objects.create(
        numero=siguiente_numero(),
        orden=orden,
        fecha=fecha or timezone.now(),
        repuestos=repuestos,
        mano_obra=orden.mano_obra,
        subtotal=subtotal,
        iva=iva,
        total=subtotal + iva,
    )
    orden.estado = OrdenTrabajo.FACTURADA
    orden.save(update_fields=["estado"])
    return factura


def registrar_pago(factura, metodo, fecha=None):
    if factura.estado == Factura.PAGADA:
        raise OperacionInvalida(f"La factura {factura.numero} ya está pagada.")
    if metodo not in dict(Factura.METODOS):
        raise OperacionInvalida("Elige un método de pago válido.")
    factura.estado = Factura.PAGADA
    factura.metodo_pago = metodo
    factura.fecha_pago = fecha or timezone.now()
    factura.save()
    return factura
