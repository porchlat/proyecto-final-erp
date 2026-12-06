
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from erp.roles import (
    ADMINISTRADOR,
    MECANICO,
    roles_requeridos,
    tiene_rol,
)

from servicios.models import Mecanico

from .usuarios_forms import UsuarioForm


Usuario = get_user_model()


@roles_requeridos(ADMINISTRADOR)
def usuarios(request):
    lista = Usuario.objects.all().order_by("username")

    return render(
        request,
        "usuarios/listado.html",
        {"usuarios": lista}
    )


# Guarda los datos y asigna el rol correspondiente.
def guardar_usuario(form, usuario=None):
    datos = form.cleaned_data

    grupo = Group.objects.get(name=datos["rol"])

    if usuario is None:
        usuario = Usuario()

    usuario.username = datos["username"]
    usuario.first_name = datos["first_name"]
    usuario.last_name = datos["last_name"]
    usuario.email = datos["email"]
    usuario.is_active = datos["activo"]

    if datos["password"]:
        usuario.set_password(datos["password"])

    usuario.save()

    # Cada empleado tendrá un rol principal.
    usuario.groups.set([grupo])

    mecanicos = Mecanico.objects.filter(usuario=usuario)

    # Elimina la vinculación anterior si corresponde.
    for mecanico in mecanicos:
        if mecanico != datos["mecanico"]:
            mecanico.usuario = None
            mecanico.save(update_fields=["usuario"])

    # Vincula la cuenta con el mecánico seleccionado.
    if datos["rol"] == MECANICO:
        mecanico = datos["mecanico"]
        mecanico.usuario = usuario
        mecanico.save(update_fields=["usuario"])

    return usuario


@roles_requeridos(ADMINISTRADOR)
def usuario_nuevo(request):
    form = UsuarioForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        # Solo el superusuario puede crear otros administradores.
        if (
            form.cleaned_data["rol"] == ADMINISTRADOR
            and not request.user.is_superuser
        ):
            raise PermissionDenied(
                "No tiene permisos para crear administradores."
            )

        usuario = guardar_usuario(form)

        messages.success(
            request,
            f"Usuario {usuario.username} registrado correctamente."
        )

        return redirect("usuarios")

    return render(
        request,
        "usuarios/formulario.html",
        {
            "form": form,
            "titulo": "Nuevo usuario"
        }
    )


@roles_requeridos(ADMINISTRADOR)
def usuario_editar(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)

    # Protege las cuentas privilegiadas.
    if usuario.is_superuser or usuario.is_staff:
        raise PermissionDenied(
            "No se puede modificar una cuenta privilegiada."
        )

    # Impide que un administrador modifique su propio acceso.
    if usuario.pk == request.user.pk:
        raise PermissionDenied(
            "No puede modificar su propia cuenta desde esta sección."
        )

    if (
        tiene_rol(usuario, ADMINISTRADOR)
        and not request.user.is_superuser
    ):
        raise PermissionDenied(
            "No puede modificar la cuenta de otro administrador."
        )

    grupo = usuario.groups.first()

    mecanico = Mecanico.objects.filter(
        usuario=usuario
    ).first()

    datos_iniciales = {
        "username": usuario.username,
        "first_name": usuario.first_name,
        "last_name": usuario.last_name,
        "email": usuario.email,
        "rol": grupo.name if grupo else "",
        "mecanico": mecanico,
        "activo": usuario.is_active,
    }

    form = UsuarioForm(
        request.POST or None,
        usuario=usuario,
        initial=datos_iniciales
    )

    if request.method == "POST" and form.is_valid():

        if (
            form.cleaned_data["rol"] == ADMINISTRADOR
            and not request.user.is_superuser
        ):
            raise PermissionDenied(
                "No tiene permisos para asignar el rol de administrador."
            )

        guardar_usuario(form, usuario)

        messages.success(
            request,
            f"Usuario {usuario.username} actualizado correctamente."
        )

        return redirect("usuarios")

    return render(
        request,
        "usuarios/formulario.html",
        {
            "form": form,
            "titulo": "Editar usuario",
            "usuario_editado": usuario
        }
    )
