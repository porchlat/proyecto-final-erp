"""Transacción principal del ERP (TPS): usar un repuesto en una orden de trabajo.

Efecto entre módulos: el repuesto registrado en la orden (módulo Servicios) descuenta
stock y crea un MovimientoInventario (módulo Inventario) enlazado a ese uso; su costo se
suma a la orden y luego pasa a la factura (módulo Financiero).
"""
from django.utils import timezone

from inventario.services import StockInsuficiente, descontar_stock

from .models import OrdenTrabajo, RepuestoUsado


class OperacionInvalida(Exception):
    """La operación no cumple una regla del negocio."""


def crear_orden(vehiculo, descripcion, mecanico=None, fecha=None):
    if mecanico is not None and not mecanico.activo:
        raise OperacionInvalida(f"{mecanico.nombre} no está activo y no puede recibir órdenes.")
    return OrdenTrabajo.objects.create(
        vehiculo=vehiculo, mecanico=mecanico, descripcion=descripcion, fecha_ingreso=fecha or timezone.now()
    )


def agregar_repuesto(orden, producto, cantidad, fecha=None):
    if orden.estado != OrdenTrabajo.ABIERTA:
        raise OperacionInvalida(f"La OT {orden.pk} está {orden.get_estado_display().lower()}: ya no admite repuestos.")
    if cantidad is None or cantidad <= 0:
        raise OperacionInvalida("La cantidad debe ser mayor que cero.")
    if producto.stock < cantidad:
        raise StockInsuficiente(
            f"Stock insuficiente de {producto.nombre}: hay {producto.stock} y se pidieron {cantidad}."
        )
    fecha = fecha or timezone.now()
    uso = RepuestoUsado.objects.create(
        orden=orden,
        producto=producto,
        cantidad=cantidad,
        precio_unitario=producto.precio_venta,
        subtotal=producto.precio_venta * cantidad,
        fecha=fecha,
    )
    try:
        descontar_stock(producto, cantidad, repuesto_usado=uso, fecha=fecha)
    except Exception:
        # Si el stock cambió entre la validación y el descuento, el uso no debe quedar registrado.
        uso.delete()
        raise
    return uso


def finalizar_orden(orden, mano_obra, fecha=None):
    if orden.estado != OrdenTrabajo.ABIERTA:
        raise OperacionInvalida(f"La OT {orden.pk} no está abierta.")
    if orden.mecanico_id is None:
        raise OperacionInvalida("Asigna un mecánico antes de finalizar la orden.")
    if mano_obra is None or mano_obra < 0:
        raise OperacionInvalida("La mano de obra no puede ser negativa.")
    orden.mano_obra = mano_obra
    orden.estado = OrdenTrabajo.FINALIZADA
    orden.fecha_cierre = fecha or timezone.now()
    orden.save()
    return orden

def asignar_mecanico(orden, mecanico):
    if orden.estado != OrdenTrabajo.ABIERTA:
        raise OperacionInvalida(
            "Solo se puede asignar un mecánico a una orden abierta."
        )

    if mecanico is None or not mecanico.activo:
        raise OperacionInvalida(
            "Debe seleccionar un mecánico activo."
        )

    orden.mecanico = mecanico
    orden.save(update_fields=["mecanico"])
    return orden
