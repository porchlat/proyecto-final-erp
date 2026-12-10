from django import template
from django.utils.html import format_html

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


# Íconos (definidos como <symbol> en templates/_iconos.html, sin CDN).
ICONO_POR_ROL = {
    "Administrador": "escudo",
    "Gerente": "grafico",
    "Recepcionista": "portapapeles",
    "Mecánico": "llave",
    "Bodeguero": "paquete",
    "Cajero": "recibo",
    "Cliente": "auto",
}


@register.simple_tag
def icono(nombre):
    return format_html(
        '<svg class="ico" aria-hidden="true" focusable="false"><use href="#i-{}"></use></svg>', nombre
    )


@register.filter
def icono_rol(usuario):
    if getattr(usuario, "is_superuser", False):
        return "escudo"
    grupo = usuario.groups.values_list("name", flat=True).first()
    return ICONO_POR_ROL.get(grupo, "persona")
