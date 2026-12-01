from django import forms


class BootstrapMixin:
    """Aplica las clases de Bootstrap a todos los campos para que los formularios se vean iguales."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            clase = "form-select" if isinstance(campo.widget, forms.Select) else "form-control"
            campo.widget.attrs["class"] = clase
