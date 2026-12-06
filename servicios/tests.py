
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from facturacion.models import Factura
from facturacion.services import facturar
from gerencia import dss, indicadores
from inventario.models import MovimientoInventario, OfertaProveedor, Producto, Proveedor
from inventario.services import StockInsuficiente

from .models import Cliente, Mecanico, OrdenTrabajo, RepuestoUsado, Vehiculo
from .services import OperacionInvalida, agregar_repuesto, crear_orden, finalizar_orden


class FlujoIntegradoTests(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_superuser(
            username="admin_prueba",
            password="PruebaTemporal2026!"
        )

        self.client.force_login(usuario)

        cliente = Cliente.objects.create(
            identificacion="1712345678",
            nombre="María Fernanda López"
        )

        self.vehiculo = Vehiculo.objects.create(
            placa="PBA1234",
            marca="Chevrolet",
            modelo="Aveo",
            anio=2016,
            cliente=cliente
        )

        self.mecanico = Mecanico.objects.create(
            nombre="Luis Guamán",
            especialidad="Motor"
        )

        self.producto = Producto.objects.create(
            codigo="R002",
            nombre="Filtro de aceite",
            precio_venta=Decimal("6.80"),
            stock=30,
            stock_minimo=25
        )

        self.orden = crear_orden(
            self.vehiculo,
            "Cambio de aceite",
            self.mecanico
        )

    def test_caso_valido_descuenta_inventario_y_suma_a_la_orden(self):
        uso = agregar_repuesto(self.orden, self.producto, 2)

        self.producto.refresh_from_db()

        self.assertEqual(self.producto.stock, 28)
        self.assertEqual(self.orden.costo_repuestos, Decimal("13.60"))

        movimiento = MovimientoInventario.objects.get(repuesto_usado=uso)

        self.assertEqual(movimiento.tipo, MovimientoInventario.SALIDA)
        self.assertEqual(movimiento.stock_resultante, 28)

    def test_excepcion_stock_insuficiente_no_cambia_nada(self):
        with self.assertRaises(StockInsuficiente):
            agregar_repuesto(self.orden, self.producto, 50)

        self.producto.refresh_from_db()

        self.assertEqual(self.producto.stock, 30)
        self.assertEqual(RepuestoUsado.objects.count(), 0)
        self.assertEqual(MovimientoInventario.objects.count(), 0)

    def test_pantalla_muestra_mensaje_de_error(self):
        respuesta = self.client.post(
            reverse("servicios:orden_agregar_repuesto", args=[self.orden.pk]),
            {"producto": self.producto.pk, "cantidad": 50},
            follow=True
        )

        self.assertContains(respuesta, "Repuesto no agregado")

    def test_orden_cerrada_no_admite_repuestos(self):
        finalizar_orden(self.orden, Decimal("15"))

        with self.assertRaises(OperacionInvalida):
            agregar_repuesto(self.orden, self.producto, 1)

    def test_factura_con_iva_y_no_se_duplica(self):
        agregar_repuesto(self.orden, self.producto, 2)
        finalizar_orden(self.orden, Decimal("15.00"))

        factura = facturar(self.orden)

        self.assertEqual(factura.subtotal, Decimal("28.60"))
        self.assertEqual(factura.iva, Decimal("4.29"))
        self.assertEqual(factura.total, Decimal("32.89"))

        self.assertEqual(
            OrdenTrabajo.objects.get(pk=self.orden.pk).estado,
            OrdenTrabajo.FACTURADA
        )

        with self.assertRaises(OperacionInvalida):
            facturar(self.orden)

        self.assertEqual(Factura.objects.count(), 1)

    def test_factura_alimenta_mis(self):
        agregar_repuesto(self.orden, self.producto, 10)
        finalizar_orden(self.orden, Decimal("0"))
        facturar(self.orden)

        self.assertEqual(
            indicadores.ingresos_por_semana()["semanas"][-1]["total"],
            Decimal("78.20")
        )

        self.assertEqual(
            indicadores.productos_bajo_minimo()["porcentaje"],
            100
        )

    def test_dss_recomienda_y_cambia_al_variar_consumo(self):
        barato = Proveedor.objects.create(
            ruc="1",
            nombre="Barato y lento"
        )

        rapido = Proveedor.objects.create(
            ruc="2",
            nombre="Caro y rápido"
        )

        OfertaProveedor.objects.create(
            proveedor=barato,
            producto=self.producto,
            costo_unitario=Decimal("4"),
            dias_entrega=4
        )

        OfertaProveedor.objects.create(
            proveedor=rapido,
            producto=self.producto,
            costo_unitario=Decimal("5"),
            dias_entrega=2
        )

        agregar_repuesto(self.orden, self.producto, 20)

        base = dss.evaluar(
            self.producto, Decimal("1000"), 5, 2, 0
        )

        self.assertEqual(
            base["recomendada"]["proveedor"],
            "Barato y lento"
        )

        self.assertEqual(
            dss.evaluar(
                self.producto, Decimal("1000"), 3, 2, 0
            )["recomendada"]["proveedor"],
            "Caro y rápido"
        )

        self.assertTrue(
            dss.analizar(
                self.producto,
                Decimal(base["necesario"] * 4),
                5, 2, 50
            )["cambia"]
        )

    def test_dss_no_recomienda_compra_con_stock_suficiente(self):
        proveedor = Proveedor.objects.create(
            ruc="3",
            nombre="Proveedor de prueba"
        )

        OfertaProveedor.objects.create(
            proveedor=proveedor,
            producto=self.producto,
            costo_unitario=Decimal("4"),
            dias_entrega=3
        )

        resultado = dss.evaluar(
            self.producto, Decimal("100"), 7, 2, 0
        )

        self.assertEqual(resultado["necesario"], 0)
        self.assertIsNone(resultado["recomendada"])

    def test_asignar_mecanico_a_orden_abierta(self):
        orden = crear_orden(
            self.vehiculo,
            "Revisión general"
        )

        respuesta = self.client.post(
            reverse("servicios:orden_asignar_mecanico", args=[orden.pk]),
            {"mecanico": self.mecanico.pk},
            follow=True
        )

        orden.refresh_from_db()

        self.assertEqual(orden.mecanico_id, self.mecanico.pk)
        self.assertContains(respuesta, "Mecánico asignado correctamente.")

    def test_no_asignar_mecanico_inactivo(self):
        mecanico = Mecanico.objects.create(
            nombre="Mecánico de prueba",
            especialidad="Motor",
            activo=False
        )

        respuesta = self.client.post(
            reverse("servicios:orden_asignar_mecanico", args=[self.orden.pk]),
            {"mecanico": mecanico.pk},
            follow=True
        )

        self.orden.refresh_from_db()

        self.assertEqual(self.orden.mecanico_id, self.mecanico.pk)
        self.assertContains(respuesta, "Seleccione un mecánico activo.")

    def test_no_cambiar_mecanico_en_orden_finalizada(self):
        finalizar_orden(self.orden, Decimal("15"))

        mecanico = Mecanico.objects.create(
            nombre="Otro mecánico",
            especialidad="Electricidad"
        )

        respuesta = self.client.post(
            reverse("servicios:orden_asignar_mecanico", args=[self.orden.pk]),
            {"mecanico": mecanico.pk},
            follow=True
        )

        self.orden.refresh_from_db()

        self.assertEqual(self.orden.mecanico_id, self.mecanico.pk)

        self.assertContains(
            respuesta,
            "Solo se puede asignar un mecánico a una orden abierta."
        )


class AutenticacionTests(TestCase):
    def setUp(self):
        self.usuario = get_user_model().objects.create_user(
            username="empleado_prueba",
            password="PruebaTemporal2026!"
        )

    def test_inicio_requiere_autenticacion(self):
        respuesta = self.client.get(reverse("inicio"))

        self.assertRedirects(
            respuesta,
            reverse("login") + "?next=/"
        )

    def test_modulos_requieren_autenticacion(self):
        rutas = [
            "servicios:ordenes",
            "inventario:productos",
            "facturacion:facturas",
            "gerencia:panel",
            "gerencia:decision"
        ]

        for ruta in rutas:
            with self.subTest(ruta=ruta):
                direccion = reverse(ruta)
                respuesta = self.client.get(direccion)

                self.assertRedirects(
                    respuesta,
                    reverse("login") + "?next=" + direccion
                )

    def test_inicio_sesion_correcto(self):
        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "empleado_prueba",
                "password": "PruebaTemporal2026!"
            }
        )

        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_contrasena_incorrecta(self):
        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "empleado_prueba",
                "password": "incorrecta"
            }
        )

        self.assertContains(
            respuesta,
            "Usuario o contraseña incorrectos."
        )

        self.assertNotIn("_auth_user_id", self.client.session)

    def test_cierre_de_sesion(self):
        self.client.force_login(self.usuario)

        respuesta = self.client.post(reverse("logout"))

        self.assertRedirects(respuesta, reverse("login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_usuario_normal_no_accede_administracion(self):
        self.client.force_login(self.usuario)

        respuesta = self.client.get(reverse("admin:index"))

        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(
            respuesta.url.startswith(reverse("admin:login"))
        )
