from django import template

from erp.roles import tiene_rol

register = template.Library()


@register.filter
def tiene_roles(usuario, roles):
    lista_roles = [
        rol.strip()
        for rol in roles.split(",")
    ]

    return tiene_rol(usuario, *lista_roles)


@register.filter
def nombre_rol(usuario):
    if not usuario.is_authenticated:
        return "Sin sesión"

    if usuario.is_superuser:
        return "Administrador"

    grupos = list(
        usuario.groups.values_list("name", flat=True)
    )

    if grupos:
        return ", ".join(grupos)

    return "Sin rol asignado"