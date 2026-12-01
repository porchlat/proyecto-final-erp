"""Reglas de negocio de Inventario y Compras."""
from django.db.models import F
from django.utils import timezone

from .models import Compra, MovimientoInventario, Producto


class StockInsuficiente(Exception):
    """Se intentó sacar más unidades de las que hay en bodega."""


def descontar_stock(producto, cantidad, *, repuesto_usado, fecha):
    """Resta stock solo si alcanza y deja el movimiento enlazado al repuesto usado.

    La condición stock__gte va dentro del mismo update, así dos órdenes simultáneas
    no pueden dejar el stock en negativo.
    """
    actualizados = Producto.objects.filter(pk=producto.pk, stock__gte=cantidad).update(
        stock=F("stock") - cantidad
    )
    if actualizados == 0:
        producto.refresh_from_db()
        raise StockInsuficiente(
            f"Stock insuficiente para {producto.nombre}: hay {producto.stock} y se pidieron {cantidad}."
        )
    producto.refresh_from_db()
    return MovimientoInventario.objects.create(
        producto=producto,
        tipo=MovimientoInventario.SALIDA,
        cantidad=cantidad,
        stock_resultante=producto.stock,
        fecha=fecha,
        repuesto_usado=repuesto_usado,
    )


def registrar_compra(oferta, cantidad, fecha=None):
    """Recibe mercadería de un proveedor: crea la compra, suma stock y registra la entrada."""
    if cantidad < oferta.pedido_minimo:
        raise ValueError(
            f"{oferta.proveedor} exige un pedido mínimo de {oferta.pedido_minimo} unidades."
        )
    fecha = fecha or timezone.now()
    compra = Compra.objects.create(
        oferta=oferta,
        cantidad=cantidad,
        costo_total=oferta.costo_unitario * cantidad,
        fecha=fecha,
    )
    producto = oferta.producto
    Producto.objects.filter(pk=producto.pk).update(stock=F("stock") + cantidad)
    producto.refresh_from_db()
    MovimientoInventario.objects.create(
        producto=producto,
        tipo=MovimientoInventario.ENTRADA,
        cantidad=cantidad,
        stock_resultante=producto.stock,
        fecha=fecha,
        compra=compra,
    )
    return compra
