from django import template

register = template.Library()


@register.filter
def signo(valor):
    """Muestra un número con signo y un decimal: +12.5 o -3.0."""
    return f"{valor:+.1f}"
