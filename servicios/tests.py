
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


class ClientePortalTests(TestCase):
    """Registro de clientes, portal "Mis vehículos" y permisos del rol Cliente."""

    def setUp(self):
        from django.contrib.auth.models import Group

        from erp.roles import CLIENTE

        self.grupo_cliente, _ = Group.objects.get_or_create(name=CLIENTE)

        self.maria = Cliente.objects.create(
            identificacion="1712345678",
            nombre="María Fernanda López",
            telefono="0991234567"
        )
        self.auto_maria = Vehiculo.objects.create(
            placa="PBA1234", marca="Chevrolet", modelo="Aveo", anio=2016, cliente=self.maria
        )

        self.carlos = Cliente.objects.create(identificacion="1723456789", nombre="Carlos Mendoza")
        self.auto_carlos = Vehiculo.objects.create(
            placa="PCD5678", marca="Kia", modelo="Sportage", anio=2020, cliente=self.carlos
        )

        self.mecanico = Mecanico.objects.create(nombre="Luis Guamán", especialidad="Motor")
        self.producto = Producto.objects.create(
            codigo="R003", nombre="Pastillas de freno", precio_venta=Decimal("32.00"), stock=10, stock_minimo=2
        )

    def _cuenta(self, cliente, username):
        usuario = get_user_model().objects.create_user(username=username, password="PruebaTemporal2026!")
        usuario.groups.add(self.grupo_cliente)
        cliente.usuario = usuario
        cliente.save()
        return usuario

    def _datos_registro(self, **cambios):
        datos = {
            "identificacion": "1755555555",
            "nombre": "Rosa Quishpe",
            "telefono": "",
            "username": "rosa",
            "password": "AutoTaller-2026",
            "confirmar_password": "AutoTaller-2026",
        }
        datos.update(cambios)
        return datos

    def test_registro_es_publico_y_aparece_en_el_login(self):
        self.assertEqual(self.client.get(reverse("registro")).status_code, 200)
        self.assertContains(self.client.get(reverse("login")), reverse("registro"))

    def test_registro_nuevo_cliente_crea_cuenta_e_inicia_sesion(self):
        respuesta = self.client.post(reverse("registro"), self._datos_registro())

        self.assertRedirects(respuesta, reverse("mis_vehiculos"))
        cliente = Cliente.objects.get(identificacion="1755555555")
        self.assertEqual(cliente.usuario.username, "rosa")
        self.assertTrue(cliente.usuario.groups.filter(name="Cliente").exists())
        self.assertEqual(int(self.client.session["_auth_user_id"]), cliente.usuario.pk)

    def test_registro_con_cedula_existente_vincula_sus_vehiculos(self):
        respuesta = self.client.post(
            reverse("registro"),
            self._datos_registro(identificacion="1712345678", telefono="0991234567", username="mafer"),
            follow=True,
        )

        self.maria.refresh_from_db()
        self.assertEqual(self.maria.usuario.username, "mafer")
        self.assertEqual(Cliente.objects.filter(identificacion="1712345678").count(), 1)
        self.assertContains(respuesta, "PBA1234")
        self.assertNotContains(respuesta, "PCD5678")

    def test_registro_con_cedula_existente_exige_el_telefono_registrado(self):
        respuesta = self.client.post(
            reverse("registro"),
            self._datos_registro(identificacion="1712345678", telefono="0000000000", username="intruso"),
        )

        self.assertContains(respuesta, "escribe el teléfono que diste en la recepción")
        self.maria.refresh_from_db()
        self.assertIsNone(self.maria.usuario)

    def test_no_se_crea_una_segunda_cuenta_para_la_misma_cedula(self):
        self._cuenta(self.maria, "maria")

        respuesta = self.client.post(
            reverse("registro"),
            self._datos_registro(identificacion="1712345678", telefono="0991234567", username="otra"),
        )

        self.assertContains(respuesta, "Ya existe una cuenta para esta cédula o RUC")
        self.assertFalse(get_user_model().objects.filter(username="otra").exists())

    def test_registro_valida_cedula_y_contrasenas(self):
        respuesta = self.client.post(
            reverse("registro"),
            self._datos_registro(identificacion="12345", confirmar_password="OtraClave-2026"),
        )

        self.assertContains(respuesta, "10 dígitos y el RUC 13 dígitos")
        self.assertContains(respuesta, "Las contraseñas no coinciden.")
        self.assertFalse(get_user_model().objects.filter(username="rosa").exists())

    def test_cliente_va_directo_a_su_portal_al_iniciar_sesion(self):
        self._cuenta(self.maria, "maria")

        respuesta = self.client.post(
            reverse("login"), {"username": "maria", "password": "PruebaTemporal2026!"}, follow=True
        )

        self.assertRedirects(respuesta, reverse("mis_vehiculos"))

    def test_portal_muestra_estado_listo_para_retirar_y_factura(self):
        self._cuenta(self.maria, "maria")
        orden = crear_orden(self.auto_maria, "Cambio de pastillas", self.mecanico)
        agregar_repuesto(orden, self.producto, 2)
        finalizar_orden(orden, Decimal("35.00"))
        factura = facturar(orden)

        self.client.login(username="maria", password="PruebaTemporal2026!")
        respuesta = self.client.get(reverse("mis_vehiculos"))

        self.assertContains(respuesta, "listo para retirar")
        self.assertContains(respuesta, "Pastillas de freno")
        self.assertContains(respuesta, factura.numero)
        self.assertContains(respuesta, str(factura.total).replace(".", ","))  # formato es-EC

    def test_portal_muestra_en_reparacion_y_solo_sus_vehiculos(self):
        self._cuenta(self.carlos, "carlos")
        crear_orden(self.auto_carlos, "Afinamiento", self.mecanico)
        crear_orden(self.auto_maria, "Trabajo de otra persona", self.mecanico)

        self.client.login(username="carlos", password="PruebaTemporal2026!")
        respuesta = self.client.get(reverse("mis_vehiculos"))

        self.assertContains(respuesta, "está en reparación")
        self.assertContains(respuesta, "PCD5678")
        self.assertNotContains(respuesta, "PBA1234")
        self.assertNotContains(respuesta, "Trabajo de otra persona")

    def test_cliente_no_entra_a_pantallas_internas(self):
        self._cuenta(self.maria, "maria")
        orden = crear_orden(self.auto_maria, "Cambio de aceite", self.mecanico)
        self.client.login(username="maria", password="PruebaTemporal2026!")

        rutas = [
            reverse("servicios:ordenes"),
            reverse("servicios:orden_detalle", args=[orden.pk]),
            reverse("servicios:clientes"),
            reverse("inventario:productos"),
            reverse("facturacion:facturas"),
            reverse("gerencia:panel"),
            reverse("usuarios"),
        ]

        for ruta in rutas:
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(ruta).status_code, 403)

    def test_personal_sin_cliente_vinculado_no_ve_el_portal(self):
        empleado = get_user_model().objects.create_user(username="empleado", password="PruebaTemporal2026!")
        self.client.force_login(empleado)

        self.assertEqual(self.client.get(reverse("mis_vehiculos")).status_code, 403)

    def test_administrador_crea_cuenta_de_cliente_vinculada(self):
        admin = get_user_model().objects.create_superuser(username="jefe", password="PruebaTemporal2026!")
        self.client.force_login(admin)

        respuesta = self.client.post(
            reverse("usuario_nuevo"),
            {
                "username": "cmendoza",
                "first_name": "Carlos",
                "last_name": "Mendoza",
                "email": "",
                "rol": "Cliente",
                "cliente": self.carlos.pk,
                "password": "AutoTaller-2026",
                "confirmar_password": "AutoTaller-2026",
                "activo": "on",
            },
        )

        self.assertRedirects(respuesta, reverse("usuarios"))
        self.carlos.refresh_from_db()
        self.assertEqual(self.carlos.usuario.username, "cmendoza")

    def test_rol_cliente_exige_elegir_el_cliente(self):
        admin = get_user_model().objects.create_superuser(username="jefe", password="PruebaTemporal2026!")
        self.client.force_login(admin)

        respuesta = self.client.post(
            reverse("usuario_nuevo"),
            {
                "username": "sincliente",
                "first_name": "Sin",
                "last_name": "Cliente",
                "rol": "Cliente",
                "password": "AutoTaller-2026",
                "confirmar_password": "AutoTaller-2026",
                "activo": "on",
            },
        )

        self.assertContains(respuesta, "Debe seleccionar el cliente correspondiente.")
        self.assertFalse(get_user_model().objects.filter(username="sincliente").exists())


class EditarMecanicoTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import Group

        Usuario = get_user_model()
        self.admin = Usuario.objects.create_user(username="admin_prueba", password="PruebaTemporal2026!")
        self.admin.groups.add(Group.objects.get_or_create(name="Administrador")[0])
        self.recepcion = Usuario.objects.create_user(username="recepcion_prueba", password="PruebaTemporal2026!")
        self.recepcion.groups.add(Group.objects.get_or_create(name="Recepcionista")[0])

        self.mecanico = Mecanico.objects.create(nombre="Pedro Andrade", especialidad="Eléctrico")
        cliente = Cliente.objects.create(identificacion="1700000001", nombre="Cliente Prueba", telefono="0990000000")
        self.vehiculo = Vehiculo.objects.create(placa="PPP-0001", marca="Kia", modelo="Rio", anio=2019, cliente=cliente)
        self.url = reverse("servicios:mecanico_editar", args=[self.mecanico.pk])

    def test_administrador_desactiva_mecanico(self):
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            self.url, {"nombre": "Pedro Andrade", "especialidad": "Eléctrico"}, follow=True
        )

        self.mecanico.refresh_from_db()
        self.assertFalse(self.mecanico.activo)
        self.assertContains(respuesta, "queda inactivo")

    def test_desactivar_con_ordenes_abiertas_avisa_y_conserva_ordenes(self):
        orden = crear_orden(self.vehiculo, "Revisión eléctrica", self.mecanico)
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            self.url, {"nombre": "Pedro Andrade", "especialidad": "Eléctrico"}, follow=True
        )

        self.assertContains(respuesta, "1 orden(es) abierta(s)")
        orden.refresh_from_db()
        self.assertEqual(orden.mecanico, self.mecanico)

    def test_mecanico_inactivo_no_recibe_ordenes_nuevas(self):
        self.mecanico.activo = False
        self.mecanico.save()

        with self.assertRaises(OperacionInvalida):
            crear_orden(self.vehiculo, "Revisión eléctrica", self.mecanico)

    def test_administrador_reactiva_mecanico(self):
        self.mecanico.activo = False
        self.mecanico.save()
        self.client.force_login(self.admin)
        self.client.post(self.url, {"nombre": "Pedro Andrade", "especialidad": "Eléctrico", "activo": "on"})

        self.mecanico.refresh_from_db()
        self.assertTrue(self.mecanico.activo)

    def test_otros_roles_no_pueden_editar(self):
        self.client.force_login(self.recepcion)

        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(
            self.client.post(self.url, {"nombre": "X", "especialidad": "Y"}).status_code, 403
        )
        self.mecanico.refresh_from_db()
        self.assertTrue(self.mecanico.activo)
