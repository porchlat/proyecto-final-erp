from django.db import models


class Producto(models.Model):
    codigo = models.CharField("código", max_length=20, unique=True)
    nombre = models.CharField(max_length=120)
    precio_venta = models.DecimalField("precio de venta", max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    stock_minimo = models.PositiveIntegerField("stock mínimo", default=0)

    class Meta:
        ordering = ["codigo"]

    def __str__(self):
        return f"{self.codigo} · {self.nombre}"

    @property
    def bajo_minimo(self):
        return self.stock < self.stock_minimo


class Proveedor(models.Model):
    ruc = models.CharField("RUC", max_length=13, unique=True)
    nombre = models.CharField(max_length=120)

    class Meta:
        ordering = ["nombre"]
        verbose_name_plural = "proveedores"

    def __str__(self):
        return self.nombre


class OfertaProveedor(models.Model):
    """Condiciones con las que un proveedor vende un producto. Las usa el DSS."""

    proveedor = models.ForeignKey(Proveedor, on_delete=models.CASCADE, related_name="ofertas")
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name="ofertas")
    costo_unitario = models.DecimalField("costo unitario", max_digits=10, decimal_places=2)
    dias_entrega = models.PositiveIntegerField("días de entrega")
    pedido_minimo = models.PositiveIntegerField("pedido mínimo", default=1)

    class Meta:
        ordering = ["costo_unitario"]

    def __str__(self):
        return f"{self.proveedor} → {self.producto.codigo} a ${self.costo_unitario}"


class Compra(models.Model):
    """Orden de compra recibida: aumenta el stock."""

    oferta = models.ForeignKey(OfertaProveedor, on_delete=models.PROTECT, related_name="compras")
    cantidad = models.PositiveIntegerField()
    costo_total = models.DecimalField("costo total", max_digits=12, decimal_places=2)
    fecha = models.DateTimeField()

    class Meta:
        ordering = ["-fecha"]

    def __str__(self):
        return f"Compra {self.pk}"


class MovimientoInventario(models.Model):
    """Registro de cada cambio de stock, con la orden de trabajo o compra que lo originó (trazabilidad)."""

    ENTRADA = "ENTRADA"
    SALIDA = "SALIDA"
    TIPOS = [(ENTRADA, "Entrada"), (SALIDA, "Salida")]

    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name="movimientos")
    tipo = models.CharField(max_length=7, choices=TIPOS)
    cantidad = models.PositiveIntegerField()
    stock_resultante = models.PositiveIntegerField("stock resultante")
    fecha = models.DateTimeField()
    repuesto_usado = models.ForeignKey(
        "servicios.RepuestoUsado", null=True, blank=True, on_delete=models.PROTECT, related_name="movimientos"
    )
    compra = models.ForeignKey(
        Compra, null=True, blank=True, on_delete=models.PROTECT, related_name="movimientos"
    )

    class Meta:
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.tipo} {self.cantidad} × {self.producto.codigo}"

    @property
    def documento(self):
        if self.repuesto_usado_id:
            return f"OT {self.repuesto_usado.orden_id}"
        if self.compra_id:
            return f"Compra {self.compra_id}"
        return "—"
