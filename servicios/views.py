
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from erp.roles import (
    ADMINISTRADOR,
    GERENTE,
    RECEPCIONISTA,
    MECANICO,
    CAJERO,
    cliente_de,
    roles_requeridos,
    tiene_rol,
)

from inventario.services import StockInsuficiente

from .forms import (
    AsignarMecanicoForm,
    ClienteForm,
    FinalizarForm,
    MecanicoForm,
    OrdenForm,
    RepuestoForm,
    VehiculoForm,
)

from .models import Cliente, Mecanico, OrdenTrabajo, Vehiculo

from .services import (
    OperacionInvalida,
    agregar_repuesto,
    asignar_mecanico,
    crear_orden,
    finalizar_orden,
)


# Determina las órdenes que puede consultar cada usuario.
def ordenes_permitidas(usuario):
    lista = OrdenTrabajo.objects.select_related(
        "vehiculo__cliente", "mecanico"
    )

    if tiene_rol(
        usuario, ADMINISTRADOR, GERENTE, RECEPCIONISTA, CAJERO
    ):
        return lista

    if tiene_rol(usuario, MECANICO):
        return lista.filter(
            mecanico__usuario=usuario,
            mecanico__activo=True
        )

    return lista.none()


# Determina las órdenes que el usuario puede modificar como mecánico.
def ordenes_editables(usuario):
    lista = OrdenTrabajo.objects.all()

    if tiene_rol(usuario, ADMINISTRADOR):
        return lista

    if tiene_rol(usuario, MECANICO):
        return lista.filter(
            mecanico__usuario=usuario,
            mecanico__activo=True
        )

    return lista.none()


@roles_requeridos(
    ADMINISTRADOR, GERENTE, RECEPCIONISTA, MECANICO, CAJERO
)
def ordenes(request):
    estado = request.GET.get("estado", "")
    lista = ordenes_permitidas(request.user)

    if estado:
        lista = lista.filter(estado=estado)

    return render(
        request,
        "servicios/ordenes.html",
        {
            "ordenes": lista[:100],
            "estado": estado,
            "estados": OrdenTrabajo.ESTADOS
        }
    )


@roles_requeridos(ADMINISTRADOR, RECEPCIONISTA)
def orden_nueva(request):
    form = OrdenForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            d = form.cleaned_data

            try:
                orden = crear_orden(
                    d["vehiculo"],
                    d["descripcion"],
                    d["mecanico"]
                )

            except OperacionInvalida as error:
                messages.error(request, str(error))

            else:
                messages.success(
                    request,
                    f"OT {orden.pk} abierta para {orden.vehiculo.placa}."
                )

                return redirect(
                    "servicios:orden_detalle",
                    pk=orden.pk
                )

        else:
            messages.error(request, "Revisa los campos marcados.")

    return render(
        request,
        "form.html",
        {"form": form, "titulo": "Abrir orden de trabajo"}
    )


@roles_requeridos(
    ADMINISTRADOR, GERENTE, RECEPCIONISTA, MECANICO, CAJERO
)
def orden_detalle(request, pk):
    orden = get_object_or_404(
        ordenes_permitidas(request.user),
        pk=pk
    )

    repuestos = list(
        orden.repuestos.select_related("producto")
    )

    movimientos = [
        movimiento
        for repuesto in repuestos
        for movimiento in repuesto.movimientos.all()
    ]

    puede_asignar = tiene_rol(
        request.user, ADMINISTRADOR, RECEPCIONISTA
    )

    puede_reparar = ordenes_editables(
        request.user
    ).filter(pk=orden.pk).exists()

    puede_facturar = tiene_rol(
        request.user, ADMINISTRADOR, CAJERO
    )

    contexto = {
        "orden": orden,
        "repuestos": repuestos,
        "movimientos": movimientos,
        "repuesto_form": RepuestoForm(),
        "asignar_form": AsignarMecanicoForm(
            initial={"mecanico": orden.mecanico_id}
        ),
        "finalizar_form": FinalizarForm(
            initial={"mano_obra": orden.mano_obra or None}
        ),
        "factura": (
            getattr(orden, "factura", None)
            if orden.estado == OrdenTrabajo.FACTURADA
            else None
        ),
        "puede_asignar": puede_asignar,
        "puede_reparar": puede_reparar,
        "puede_facturar": puede_facturar,
    }

    return render(
        request,
        "servicios/orden_detalle.html",
        contexto
    )


@roles_requeridos(ADMINISTRADOR, MECANICO)
@require_POST
def orden_agregar_repuesto(request, pk):
    orden = get_object_or_404(
        ordenes_editables(request.user),
        pk=pk
    )

    form = RepuestoForm(request.POST)

    if not form.is_valid():
        messages.error(
            request,
            "Elige un repuesto y una cantidad mayor que cero."
        )

        return redirect("servicios:orden_detalle", pk=pk)

    producto = form.cleaned_data["producto"]
    cantidad = form.cleaned_data["cantidad"]

    try:
        uso = agregar_repuesto(orden, producto, cantidad)

    except (StockInsuficiente, OperacionInvalida) as error:
        messages.error(request, f"Repuesto no agregado. {error}")

    else:
        producto.refresh_from_db()

        messages.success(
            request,
            f"Se agregaron {uso.cantidad} × {producto.nombre} "
            f"(${uso.subtotal}) a la OT {orden.pk}. "
            f"Inventario actualizado: quedan {producto.stock}."
        )

    return redirect("servicios:orden_detalle", pk=pk)


@roles_requeridos(ADMINISTRADOR, RECEPCIONISTA)
@require_POST
def orden_asignar_mecanico(request, pk):
    orden = get_object_or_404(OrdenTrabajo, pk=pk)
    form = AsignarMecanicoForm(request.POST)

    if not form.is_valid():
        messages.error(request, "Seleccione un mecánico activo.")

        return redirect("servicios:orden_detalle", pk=pk)

    try:
        asignar_mecanico(
            orden,
            form.cleaned_data["mecanico"]
        )

    except OperacionInvalida as error:
        messages.error(request, str(error))

    else:
        messages.success(
            request,
            "Mecánico asignado correctamente."
        )

    return redirect("servicios:orden_detalle", pk=pk)


@roles_requeridos(ADMINISTRADOR, MECANICO)
@require_POST
def orden_finalizar(request, pk):
    orden = get_object_or_404(
        ordenes_editables(request.user),
        pk=pk
    )

    form = FinalizarForm(request.POST)

    if not form.is_valid():
        messages.error(
            request,
            "Ingresa un valor de mano de obra válido."
        )

        return redirect("servicios:orden_detalle", pk=pk)

    try:
        finalizar_orden(
            orden,
            form.cleaned_data["mano_obra"]
        )

    except OperacionInvalida as error:
        messages.error(
            request,
            f"No se pudo finalizar. {error}"
        )

    else:
        messages.success(
            request,
            f"OT {orden.pk} finalizada. Ya se puede facturar."
        )

    return redirect("servicios:orden_detalle", pk=pk)


def _listado(request, modelo, plantilla, titulo, url_nuevo):
    return render(
        request,
        plantilla,
        {
            "objetos": modelo.objects.all(),
            "titulo": titulo,
            "url_nuevo": url_nuevo
        }
    )


@roles_requeridos(ADMINISTRADOR, GERENTE, RECEPCIONISTA)
def clientes(request):
    return _listado(
        request,
        Cliente,
        "servicios/clientes.html",
        "Clientes",
        "servicios:cliente_nuevo"
    )


@roles_requeridos(ADMINISTRADOR, GERENTE, RECEPCIONISTA)
def vehiculos(request):
    return render(
        request,
        "servicios/vehiculos.html",
        {"objetos": Vehiculo.objects.select_related("cliente")}
    )


@roles_requeridos(ADMINISTRADOR, GERENTE, RECEPCIONISTA)
def mecanicos(request):
    return _listado(
        request,
        Mecanico,
        "servicios/mecanicos.html",
        "Mecánicos",
        "servicios:mecanico_nuevo"
    )


def _crear(request, form_class, titulo, destino, mensaje):
    form = form_class(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            objeto = form.save()

            messages.success(
                request,
                mensaje.format(objeto)
            )

            return redirect(destino)

        messages.error(request, "Revisa los campos marcados.")

    return render(
        request,
        "form.html",
        {"form": form, "titulo": titulo}
    )


@roles_requeridos(ADMINISTRADOR, RECEPCIONISTA)
def cliente_nuevo(request):
    return _crear(
        request,
        ClienteForm,
        "Nuevo cliente",
        "servicios:clientes",
        "Cliente {} registrado."
    )


@roles_requeridos(ADMINISTRADOR, RECEPCIONISTA)
def vehiculo_nuevo(request):
    return _crear(
        request,
        VehiculoForm,
        "Nuevo vehículo",
        "servicios:vehiculos",
        "Vehículo {} registrado."
    )


@roles_requeridos(ADMINISTRADOR)
def mecanico_nuevo(request):
    return _crear(
        request,
        MecanicoForm,
        "Nuevo mecánico",
        "servicios:mecanicos",
        "Mecánico {} registrado."
    )


@roles_requeridos(ADMINISTRADOR)
def mecanico_editar(request, pk):
    mecanico = get_object_or_404(Mecanico, pk=pk)
    form = MecanicoForm(request.POST or None, instance=mecanico)

    if request.method == "POST":
        if form.is_valid():
            mecanico = form.save()
            estado = "activo" if mecanico.activo else "inactivo"
            messages.success(request, f"Mecánico {mecanico.nombre} actualizado: queda {estado}.")

            if not mecanico.activo:
                abiertas = mecanico.ordenes.filter(estado=OrdenTrabajo.ABIERTA).count()
                if abiertas:
                    messages.warning(
                        request,
                        f"{mecanico.nombre} tiene {abiertas} orden(es) abierta(s). Ya no recibirá "
                        "órdenes nuevas; reasigna esas órdenes a otro mecánico desde su detalle.",
                    )

            return redirect("servicios:mecanicos")

        messages.error(request, "Revisa los campos marcados.")

    return render(
        request,
        "form.html",
        {"form": form, "titulo": f"Editar mecánico: {mecanico.nombre}"},
    )


# Pasos que ve el cliente en el portal, en orden.
PASOS_CLIENTE = [
    "Recibido",
    "En reparación",
    "Reparación terminada",
    "Listo para retirar",
]


def paso_cliente(orden):
    """Traduce el estado interno de la orden al paso que entiende el cliente (1 a 4)."""

    if orden.estado == OrdenTrabajo.FACTURADA:
        return 4

    if orden.estado == OrdenTrabajo.FINALIZADA:
        return 3

    if orden.mecanico_id or orden.repuestos.exists():
        return 2

    return 1


def mis_vehiculos(request):
    """Portal del cliente: solo sus vehículos, el estado de la orden actual y el historial."""

    cliente = cliente_de(request.user)

    if cliente is None:
        raise PermissionDenied(
            "Esta sección es solo para clientes con una cuenta vinculada."
        )

    vehiculos = []

    for vehiculo in cliente.vehiculos.all():
        ordenes = list(
            vehiculo.ordenes.select_related("mecanico", "factura").prefetch_related(
                "repuestos__producto"
            )
        )

        actual = None

        for orden in ordenes:
            factura = getattr(orden, "factura", None)
            pagada = factura is not None and factura.estado == factura.PAGADA

            if not pagada:
                actual = orden
                break

        detalle = None

        if actual is not None:
            paso = paso_cliente(actual)
            factura = getattr(actual, "factura", None)

            detalle = {
                "orden": actual,
                "paso": paso,
                "nombre_paso": PASOS_CLIENTE[paso - 1],
                "pasos": [
                    {"numero": i, "nombre": nombre, "hecho": i <= paso}
                    for i, nombre in enumerate(PASOS_CLIENTE, start=1)
                ],
                "repuestos": list(actual.repuestos.all()),
                "factura": factura,
            }

        vehiculos.append({
            "vehiculo": vehiculo,
            "actual": detalle,
            "historial": [o for o in ordenes if o != actual],
        })

    return render(
        request,
        "servicios/mis_vehiculos.html",
        {"cliente": cliente, "vehiculos": vehiculos}
    )
