
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from erp.roles import ROLES, MECANICO
from servicios.models import Mecanico


Usuario = get_user_model()


class UsuarioForm(forms.Form):

    username = forms.CharField(
        label="Nombre de usuario",
        max_length=150
    )

    first_name = forms.CharField(
        label="Nombres",
        max_length=150
    )

    last_name = forms.CharField(
        label="Apellidos",
        max_length=150
    )

    email = forms.EmailField(
        label="Correo electrónico",
        required=False
    )

    rol = forms.ChoiceField(
        label="Rol del usuario",
        choices=[("", "Seleccione un rol")] + [
            (rol, rol) for rol in ROLES
        ]
    )

    mecanico = forms.ModelChoiceField(
        label="Mecánico vinculado",
        queryset=Mecanico.objects.none(),
        required=False,
        empty_label="Seleccione un mecánico"
    )

    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(),
        required=False
    )

    confirmar_password = forms.CharField(
        label="Confirmar contraseña",
        widget=forms.PasswordInput(),
        required=False
    )

    activo = forms.BooleanField(
        label="Cuenta activa",
        initial=True,
        required=False
    )

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.usuario = usuario

        mecanicos = Mecanico.objects.filter(
            activo=True,
            usuario__isnull=True
        )

        if usuario:
            mecanicos = (
                mecanicos |
                Mecanico.objects.filter(usuario=usuario)
            )

        self.fields["mecanico"].queryset = mecanicos

        if usuario:
            self.fields["password"].help_text = (
                "Dejar vacío para conservar la contraseña actual."
            )
        else:
            self.fields["password"].required = True
            self.fields["confirmar_password"].required = True

        for campo in self.fields.values():

            if isinstance(campo.widget, forms.CheckboxInput):
                campo.widget.attrs["class"] = "form-check-input"

            elif isinstance(campo.widget, forms.Select):
                campo.widget.attrs["class"] = "form-select"

            else:
                campo.widget.attrs["class"] = "form-control"

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        campo = Usuario._meta.get_field("username")
        campo.run_validators(username)

        usuarios = Usuario.objects.filter(
            username__iexact=username
        )

        if self.usuario:
            usuarios = usuarios.exclude(pk=self.usuario.pk)

        if usuarios.exists():
            raise forms.ValidationError(
                "Este nombre de usuario ya está registrado."
            )

        return username

    def clean(self):
        datos = super().clean()

        password = datos.get("password")
        confirmar = datos.get("confirmar_password")
        rol = datos.get("rol")
        mecanico = datos.get("mecanico")

        if password != confirmar:
            self.add_error(
                "confirmar_password",
                "Las contraseñas no coinciden."
            )

        if password:
            usuario_validacion = Usuario(
                username=datos.get("username", ""),
                first_name=datos.get("first_name", ""),
                last_name=datos.get("last_name", ""),
                email=datos.get("email", "")
            )

            try:
                validate_password(password, usuario_validacion)

            except forms.ValidationError as error:
                self.add_error("password", error)

        if rol == MECANICO and not mecanico:
            self.add_error(
                "mecanico",
                "Debe seleccionar el mecánico correspondiente."
            )

        elif rol != MECANICO and mecanico:
            self.add_error(
                "mecanico",
                "Solo las cuentas con rol de mecánico pueden vincularse."
            )

        return datos
