"""Carga datos de prueba del taller: repuestos, proveedores, clientes, vehículos,
mecánicos y 4 semanas de órdenes de trabajo con sus facturas.

Uso:  python manage.py cargar_datos          (solo si la base está vacía)
      python manage.py cargar_datos --reset  (borra todo y vuelve a cargar)
"""
import random
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.utils import timezone

from facturacion.models import Factura
from facturacion.services import facturar, registrar_pago
from inventario.models import Compra, MovimientoInventario, OfertaProveedor, Producto, Proveedor
from inventario.services import registrar_compra
from servicios.models import Cliente, Mecanico, OrdenTrabajo, RepuestoUsado, Vehiculo
from erp.roles import CLIENTE, ROLES
from servicios.services import agregar_repuesto, crear_orden, finalizar_orden

# código, nombre, precio de venta, stock mínimo, compra inicial
REPUESTOS = [
    ("R001", "Aceite de motor 10W-30 (galón)", "28.50", 20, 40),
    ("R002", "Filtro de aceite", "6.80", 25, 48),
    ("R003", "Pastillas de freno delanteras", "32.00", 10, 27),
    ("R004", "Batería 12V 60Ah", "115.00", 4, 15),
    ("R005", "Bujía de iridio", "9.50", 40, 100),
    ("R006", "Refrigerante (galón)", "12.90", 15, 50),
]

PROVEEDORES = [
    ("1790011223001", "Importadora AutoAndes"),          # barata pero lenta
    ("0990044556001", "Repuestos Express Guayaquil"),    # cara pero rápida
    ("1790077889001", "Lubricantes y Partes del Valle"),  # intermedia, pide mínimo alto
]
# factor de costo sobre el precio de venta, días de entrega, pedido mínimo
CONDICIONES = [(Decimal("0.62"), 7, 20), (Decimal("0.72"), 2, 5), (Decimal("0.66"), 4, 30)]

CLIENTES = [
    ("1712345678", "María Fernanda López", "0991234567"),
    ("1723456789", "Carlos Mendoza", "0987654321"),
    ("1798765432001", "Transportes Sierra Norte S.A.", "022345678"),
    ("0912345678", "Ana Lucía Vera", "0998877665"),
]
VEHICULOS = [  # placa, marca, modelo, año, índice del cliente
    ("PBA-1234", "Chevrolet", "Aveo", 2016, 0),
    ("PCD-5678", "Kia", "Sportage", 2020, 1),
    ("PTS-1001", "Hino", "Dutro", 2018, 2),
    ("PTS-1002", "Hino", "Dutro", 2019, 2),
    ("GSE-4321", "Toyota", "Hilux", 2021, 3),
    ("PBX-9876", "Hyundai", "Accent", 2015, 1),
]
MECANICOS = [("Luis Guamán", "Motor"), ("Jorge Pillajo", "Frenos y suspensión"), ("Pedro Andrade", "Eléctrico")]

# Cuentas de demostración del portal del cliente: usuario, contraseña, índice del cliente.
CUENTAS_CLIENTE = [("maria", "cliente123", 0), ("carlos", "cliente123", 1)]

# Cuentas de demostración del personal: usuario, contraseña, rol, nombre, índice del mecánico vinculado.
# Solo para pruebas locales y la demostración; en producción se crean desde Gestión de usuarios.
CUENTAS_PERSONAL = [
    ("admin", "admin123", "Administrador", "Ana Administradora", None),
    ("gerente", "gerente123", "Gerente", "Gabriel Gerente", None),
    ("recepcion", "recepcion123", "Recepcionista", "Rosa Recepcionista", None),
    ("mecanico", "mecanico123", "Mecánico", "Luis", 0),
    ("mecanico2", "mecanico123", "Mecánico", "Jorge", 1),
    ("bodega", "bodega123", "Bodeguero", "Bruno Bodeguero", None),
    ("caja", "caja123", "Cajero", "Carla Cajera", None),
]

SERVICIOS = [  # descripción, repuestos que suele usar (código, cantidad mínima, máxima), mano de obra
    ("Cambio de aceite y filtro", [("R001", 1, 2), ("R002", 1, 1)], "15.00"),
    ("Cambio de pastillas de freno", [("R003", 1, 2)], "35.00"),
    ("Afinamiento de motor", [("R005", 4, 6), ("R002", 1, 1)], "45.00"),
    ("Cambio de batería", [("R004", 1, 1)], "10.00"),
    ("Mantenimiento del sistema de enfriamiento", [("R006", 1, 2)], "25.00"),
]


class Command(BaseCommand):
    help = "Carga datos de prueba para demostrar el flujo Servicios → Inventario → Facturación → MIS → DSS."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Borra los datos existentes antes de cargar.")

    def handle(self, *args, **opciones):
        if opciones["reset"]:
            for modelo in (MovimientoInventario, Factura, RepuestoUsado, OrdenTrabajo, Compra, OfertaProveedor,
                           Proveedor, Producto, Vehiculo, Cliente, Mecanico):
                modelo.objects.all().delete()
        elif Producto.objects.exists():
            self.stdout.write(self.style.WARNING("Ya hay datos. Usa --reset para recargarlos."))
            return

        aleatorio = random.Random(2026)
        ahora = timezone.now()
        inicio = ahora - timedelta(days=28)

        proveedores = [Proveedor.objects.create(ruc=r, nombre=n) for r, n in PROVEEDORES]
        clientes = [Cliente.objects.create(identificacion=i, nombre=n, telefono=t) for i, n, t in CLIENTES]
        vehiculos = [
            Vehiculo.objects.create(placa=p, marca=m, modelo=mo, anio=a, cliente=clientes[c])
            for p, m, mo, a, c in VEHICULOS
        ]
        mecanicos = [Mecanico.objects.create(nombre=n, especialidad=e) for n, e in MECANICOS]

        repuestos = {}
        for codigo, nombre, precio, minimo, inicial in REPUESTOS:
            producto = Producto.objects.create(
                codigo=codigo, nombre=nombre, precio_venta=Decimal(precio), stock=0, stock_minimo=minimo
            )
            ofertas = [
                OfertaProveedor.objects.create(
                    proveedor=proveedor,
                    producto=producto,
                    costo_unitario=(producto.precio_venta * factor).quantize(Decimal("0.01")),
                    dias_entrega=dias,
                    pedido_minimo=pedido_minimo,
                )
                for proveedor, (factor, dias, pedido_minimo) in zip(proveedores, CONDICIONES)
            ]
            registrar_compra(ofertas[1], inicial, fecha=inicio - timedelta(days=1))
            repuestos[codigo] = producto

        num_ordenes = 0
        for dia in range(28):
            por_dia = 2 + (1 if aleatorio.random() < dia / 27 else 0)  # el trabajo crece durante el mes
            for _ in range(por_dia):
                descripcion, usos, mano_obra = aleatorio.choice(SERVICIOS)
                fecha = inicio + timedelta(days=dia, hours=aleatorio.randint(8, 16))
                orden = crear_orden(aleatorio.choice(vehiculos), descripcion, aleatorio.choice(mecanicos), fecha=fecha)
                for codigo, minimo, maximo in usos:
                    producto = repuestos[codigo]
                    producto.refresh_from_db()
                    cantidad = aleatorio.randint(minimo, maximo)
                    if cantidad <= producto.stock:
                        agregar_repuesto(orden, producto, cantidad, fecha=fecha + timedelta(hours=1))
                num_ordenes += 1
                if dia >= 27 and aleatorio.random() < 0.6:
                    continue  # algunas órdenes de hoy siguen abiertas
                finalizar_orden(orden, Decimal(mano_obra), fecha=fecha + timedelta(hours=3))
                if dia >= 26 and aleatorio.random() < 0.5:
                    continue  # finalizadas pendientes de facturar
                factura = facturar(orden, fecha=fecha + timedelta(hours=4))
                if aleatorio.random() < 0.85:
                    registrar_pago(factura, aleatorio.choice(["EFECTIVO", "TARJETA", "TRANSFERENCIA"]),
                                   fecha=fecha + timedelta(hours=4))

        self._casos_portal_cliente(clientes, vehiculos, mecanicos, repuestos, ahora)

        self.stdout.write(
            self.style.SUCCESS(
                f"Datos cargados: {len(repuestos)} repuestos, {len(proveedores)} proveedores, {len(clientes)} clientes, "
                f"{len(vehiculos)} vehículos, {len(mecanicos)} mecánicos y {num_ordenes} órdenes de trabajo."
            )
        )

    def _casos_portal_cliente(self, clientes, vehiculos, mecanicos, repuestos, ahora):
        """Deja un auto listo para retirar (María) y otro en reparación (Carlos), con sus cuentas."""

        def usar(orden, codigo, cantidad, fecha):
            producto = repuestos[codigo]
            producto.refresh_from_db()
            if producto.stock < cantidad:
                oferta = OfertaProveedor.objects.filter(producto=producto).order_by("dias_entrega").first()
                registrar_compra(oferta, max(cantidad, oferta.pedido_minimo), fecha=fecha)
            agregar_repuesto(orden, producto, cantidad, fecha=fecha)

        # María: frenos cambiados y facturados, pendiente de pago -> "Listo para retirar".
        lista = crear_orden(vehiculos[0], "Cambio de pastillas de freno", mecanicos[1], fecha=ahora - timedelta(hours=3))
        usar(lista, "R003", 2, ahora - timedelta(hours=2, minutes=30))
        finalizar_orden(lista, Decimal("35.00"), fecha=ahora - timedelta(hours=1, minutes=30))
        facturar(lista, fecha=ahora - timedelta(hours=1))

        # Carlos: afinamiento en curso -> "En reparación".
        en_curso = crear_orden(vehiculos[1], "Afinamiento de motor", mecanicos[0], fecha=ahora - timedelta(hours=2))
        usar(en_curso, "R005", 4, ahora - timedelta(hours=1))

        for rol in ROLES:
            Group.objects.get_or_create(name=rol)
        grupo_cliente = Group.objects.get(name=CLIENTE)
        Usuario = get_user_model()

        for usuario, clave, indice in CUENTAS_CLIENTE:
            Usuario.objects.filter(username=usuario).delete()
            cliente = clientes[indice]
            cuenta = Usuario.objects.create_user(
                username=usuario, password=clave, first_name=cliente.nombre.split()[0]
            )
            cuenta.groups.add(grupo_cliente)
            cliente.usuario = cuenta
            cliente.save(update_fields=["usuario"])

        crear_cuentas_personal(mecanicos)


def crear_cuentas_personal(mecanicos):
    """Crea (o vuelve a crear) las cuentas demo del personal y vincula los mecánicos."""
    Usuario = get_user_model()
    for usuario, clave, rol, nombre, indice in CUENTAS_PERSONAL:
        Group.objects.get_or_create(name=rol)
        Usuario.objects.filter(username=usuario).delete()
        partes = nombre.split()
        cuenta = Usuario.objects.create_user(
            username=usuario, password=clave, first_name=partes[0], last_name=" ".join(partes[1:])
        )
        cuenta.groups.add(Group.objects.get(name=rol))
        if indice is not None:
            mecanico = mecanicos[indice]
            mecanico.usuario = cuenta
            mecanico.save(update_fields=["usuario"])
