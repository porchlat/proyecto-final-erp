from decimal import Decimal

from django.db import models

IVA = Decimal("0.15")  # tarifa de IVA vigente en Ecuador


class Factura(models.Model):
    PENDIENTE = "PENDIENTE"
    PAGADA = "PAGADA"
    ESTADOS = [(PENDIENTE, "Pendiente de pago"), (PAGADA, "Pagada")]
    METODOS = [("EFECTIVO", "Efectivo"), ("TARJETA", "Tarjeta"), ("TRANSFERENCIA", "Transferencia")]

    numero = models.CharField("número", max_length=17, unique=True)
    orden = models.OneToOneField("servicios.OrdenTrabajo", on_delete=models.PROTECT, related_name="factura")
    fecha = models.DateTimeField()
    repuestos = models.DecimalField(max_digits=12, decimal_places=2)
    mano_obra = models.DecimalField("mano de obra", max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    iva = models.DecimalField("IVA", max_digits=12, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    estado = models.CharField(max_length=9, choices=ESTADOS, default=PENDIENTE)
    metodo_pago = models.CharField("método de pago", max_length=13, choices=METODOS, blank=True)
    fecha_pago = models.DateTimeField("fecha de pago", null=True, blank=True)

    class Meta:
        ordering = ["-fecha"]

    def __str__(self):
        return f"Factura {self.numero}"
