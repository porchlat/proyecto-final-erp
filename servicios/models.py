
from decimal import Decimal

from django.conf import settings
from django.db import models


class Cliente(models.Model):
    identificacion = models.CharField("cédula o RUC", max_length=13, unique=True)
    nombre = models.CharField(max_length=120)
    telefono = models.CharField("teléfono", max_length=15, blank=True)

    # Cuenta con la que el cliente consulta el estado de sus vehículos.
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="perfil_cliente"
    )

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Vehiculo(models.Model):
    placa = models.CharField(max_length=8, unique=True)
    marca = models.CharField(max_length=40)
    modelo = models.CharField(max_length=40)
    anio = models.PositiveIntegerField("año")
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="vehiculos"
    )

    class Meta:
        ordering = ["placa"]
        verbose_name = "vehículo"

    def __str__(self):
        return f"{self.placa} · {self.marca} {self.modelo}"


class Mecanico(models.Model):
    nombre = models.CharField(max_length=120)
    especialidad = models.CharField(max_length=60)
    activo = models.BooleanField(default=True)

    # Cuenta de usuario vinculada al mecánico.
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="perfil_mecanico"
    )

    class Meta:
        ordering = ["nombre"]
        verbose_name = "mecánico"

    def __str__(self):
        return f"{self.nombre} ({self.especialidad})"


class OrdenTrabajo(models.Model):
    ABIERTA = "ABIERTA"
    FINALIZADA = "FINALIZADA"
    FACTURADA = "FACTURADA"

    ESTADOS = [
        (ABIERTA, "Abierta"),
        (FINALIZADA, "Finalizada"),
        (FACTURADA, "Facturada")
    ]

    vehiculo = models.ForeignKey(
        Vehiculo,
        on_delete=models.PROTECT,
        related_name="ordenes"
    )

    mecanico = models.ForeignKey(
        Mecanico,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="ordenes",
        verbose_name="mecánico"
    )

    descripcion = models.TextField("trabajo solicitado")
    estado = models.CharField(max_length=10, choices=ESTADOS, default=ABIERTA)

    mano_obra = models.DecimalField(
        "mano de obra",
        max_digits=10,
        decimal_places=2,
        default=Decimal("0")
    )

    fecha_ingreso = models.DateTimeField("fecha de ingreso")
    fecha_cierre = models.DateTimeField("fecha de cierre", null=True, blank=True)

    class Meta:
        ordering = ["-fecha_ingreso"]
        verbose_name = "orden de trabajo"
        verbose_name_plural = "órdenes de trabajo"

    def __str__(self):
        return f"OT {self.pk}"

    @property
    def cliente(self):
        return self.vehiculo.cliente

    @property
    def costo_repuestos(self):
        return sum(
            (r.subtotal for r in self.repuestos.all()),
            Decimal("0")
        )

    @property
    def subtotal(self):
        return self.costo_repuestos + self.mano_obra


class RepuestoUsado(models.Model):
    """Repuesto instalado en una orden de trabajo. Su registro descuenta el inventario."""

    orden = models.ForeignKey(
        OrdenTrabajo,
        on_delete=models.PROTECT,
        related_name="repuestos"
    )

    producto = models.ForeignKey(
        "inventario.Producto",
        on_delete=models.PROTECT,
        related_name="usos"
    )

    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(
        "precio unitario",
        max_digits=10,
        decimal_places=2
    )

    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    fecha = models.DateTimeField()

    class Meta:
        ordering = ["fecha"]
        verbose_name = "repuesto usado"
        verbose_name_plural = "repuestos usados"

    def __str__(self):
        return f"{self.cantidad} × {self.producto.nombre} en OT {self.orden_id}"

