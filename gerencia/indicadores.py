"""MIS: indicadores calculados con las transacciones registradas en el ERP."""
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from inventario.models import Producto
from facturacion.models import Factura


def ingresos_por_semana(semanas=4, ahora=None):
    """Indicador 1. Ingresos facturados por semana.

    Fórmula: suma de Factura.total con fecha dentro de cada semana (7 días).
    Período: las últimas `semanas` semanas, la más reciente al final.
    Pregunta de gestión: ¿los ingresos suben o bajan semana a semana?
    """
    ahora = ahora or timezone.now()
    filas = []
    for i in range(semanas, 0, -1):
        inicio = ahora - timedelta(days=7 * i)
        fin = inicio + timedelta(days=7)
        facturas = list(Factura.objects.filter(fecha__gte=inicio, fecha__lt=fin))
        total = sum((f.total for f in facturas), Decimal("0"))
        filas.append({"inicio": inicio, "fin": fin, "total": total, "num_facturas": len(facturas)})
    maximo = max((f["total"] for f in filas), default=Decimal("0")) or Decimal("1")
    for f in filas:
        f["porcentaje_barra"] = int(f["total"] / maximo * 100)
    variacion = None
    if len(filas) >= 2 and filas[-2]["total"]:
        variacion = (filas[-1]["total"] - filas[-2]["total"]) / filas[-2]["total"] * 100
    return {"semanas": filas, "variacion": variacion}


def productos_bajo_minimo():
    """Indicador 2. Porcentaje de repuestos bajo su stock mínimo.

    Fórmula: repuestos con stock < stock_minimo / total de repuestos × 100.
    Período: al corte del momento de la consulta.
    Pregunta de gestión: ¿qué tan expuesto está el taller a detener reparaciones por falta de repuestos?
    """
    productos = list(Producto.objects.all())
    bajo = [p for p in productos if p.bajo_minimo]
    porcentaje = (len(bajo) / len(productos) * 100) if productos else 0
    return {"total": len(productos), "bajo": bajo, "porcentaje": porcentaje}
