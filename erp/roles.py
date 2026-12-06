
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


# Roles disponibles dentro del ERP.
ADMINISTRADOR = "Administrador"
GERENTE = "Gerente"
RECEPCIONISTA = "Recepcionista"
MECANICO = "Mecánico"
BODEGUERO = "Bodeguero"
CAJERO = "Cajero"

ROLES = [
    ADMINISTRADOR,
    GERENTE,
    RECEPCIONISTA,
    MECANICO,
    BODEGUERO,
    CAJERO,
]


def tiene_rol(usuario, *roles):
    # Comprueba si el usuario tiene alguno de los roles permitidos.
    if not usuario.is_authenticated or not usuario.is_active:
        return False

    if usuario.is_superuser:
        return True

    return usuario.groups.filter(name__in=roles).exists()


def roles_requeridos(*roles):
    # Restringe el acceso a una vista según el rol del usuario.
    def decorador(vista):
        @login_required
        @wraps(vista)
        def comprobar_acceso(request, *args, **kwargs):
            if not tiene_rol(request.user, *roles):
                raise PermissionDenied(
                    "No tiene permisos para realizar esta operación."
                )

            return vista(request, *args, **kwargs)

        return comprobar_acceso

    return decorador
