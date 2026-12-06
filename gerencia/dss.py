
"""DSS: ¿a qué proveedor conviene comprar para reabastecer un repuesto?

Alternativas: las ofertas de los proveedores registradas en el ERP.
Datos del ERP: repuestos usados en órdenes de trabajo de las últimas 4 semanas (demanda),
stock actual y stock mínimo.
Restricciones: presupuesto disponible y plazo máximo de entrega.
Supuesto que se varía: la demanda semanal (por ejemplo +20 %).
Regla de recomendación: entre las alternativas que cumplen las restricciones,
la de menor costo total; si empatan, la que llega antes.
"""
import math
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from servicios.models import RepuestoUsado

SEMANAS_HISTORIA = 4


def demanda_semanal(producto, ahora=None):
    ahora = ahora or timezone.now()
    desde = ahora - timedelta(days=7 * SEMANAS_HISTORIA)
    unidades = sum(u.cantidad for u in RepuestoUsado.objects.filter(producto=producto, fecha__gte=desde))
    return unidades / SEMANAS_HISTORIA


def evaluar(producto, presupuesto, plazo_maximo, semanas_cobertura, variacion_demanda=0, ahora=None):
    demanda_base = demanda_semanal(producto, ahora)
    demanda = demanda_base * (1 + variacion_demanda / 100)
    necesario = max(math.ceil(demanda * semanas_cobertura) + producto.stock_minimo - producto.stock, 0)
    demanda_diaria = demanda / 7

    alternativas = []
    for oferta in producto.ofertas.select_related("proveedor").all():
        cantidad = max(necesario, oferta.pedido_minimo) if necesario else 0
        costo = oferta.costo_unitario * cantidad
        unidades_en_espera = demanda_diaria * oferta.dias_entrega
        alternativas.append(
            {
                "oferta": oferta,
                "proveedor": oferta.proveedor.nombre,
                "cantidad": cantidad,
                "costo_total": costo,
                "dias_entrega": oferta.dias_entrega,
                "cumple_presupuesto": costo <= presupuesto,
                "cumple_plazo": oferta.dias_entrega <= plazo_maximo,
                "riesgo_quiebre": unidades_en_espera > producto.stock,
            }
        )
    for a in alternativas:
        a["factible"] = a["cumple_presupuesto"] and a["cumple_plazo"]

    factibles = [a for a in alternativas if a["factible"]]

    # Recomendar una compra solo cuando sea necesario reabastecer.
    if necesario > 0:
        recomendada = min(
            factibles,
            key=lambda a: (a["costo_total"], a["dias_entrega"]),
            default=None
        )
    else:
        recomendada = None

    for a in alternativas:
        a["recomendada"] = a is recomendada

    return {
        "demanda_base": demanda_base,
        "demanda": demanda,
        "variacion": variacion_demanda,
        "necesario": necesario,
        "alternativas": alternativas,
        "recomendada": recomendada,
    }


def analizar(producto, presupuesto, plazo_maximo, semanas_cobertura, variacion_demanda):
    """Escenario base frente al escenario con el supuesto modificado."""
    presupuesto = Decimal(presupuesto)
    base = evaluar(producto, presupuesto, plazo_maximo, semanas_cobertura, 0)
    escenario = evaluar(producto, presupuesto, plazo_maximo, semanas_cobertura, variacion_demanda)
    rec_base = base["recomendada"]["proveedor"] if base["recomendada"] else None
    rec_esc = escenario["recomendada"]["proveedor"] if escenario["recomendada"] else None
    return {"base": base, "escenario": escenario, "cambia": rec_base != rec_esc}
