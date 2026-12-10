
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from erp.roles import CLIENTE, MECANICO, ROLES
from servicios.models import Cliente, Mecanico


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

    cliente = forms.ModelChoiceField(
        label="Cliente vinculado",
        queryset=Cliente.objects.none(),
        required=False,
        empty_label="Seleccione un cliente"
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

        clientes = Cliente.objects.filter(usuario__isnull=True)

        if usuario:
            clientes = (
                clientes |
                Cliente.objects.filter(usuario=usuario)
            )

        self.fields["cliente"].queryset = clientes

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
        cliente = datos.get("cliente")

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

        if rol == CLIENTE and not cliente:
            self.add_error(
                "cliente",
                "Debe seleccionar el cliente correspondiente."
            )

        elif rol != CLIENTE and cliente:
            self.add_error(
                "cliente",
                "Solo las cuentas con rol de cliente pueden vincularse "
                "a un cliente."
            )

        return datos


class RegistroClienteForm(forms.Form):
    """Registro público: el cliente crea su propia cuenta para seguir sus vehículos."""

    identificacion = forms.CharField(
        label="Cédula o RUC",
        max_length=13,
        help_text="10 dígitos (cédula) o 13 dígitos (RUC)."
    )

    nombre = forms.CharField(
        label="Nombre completo",
        max_length=120
    )

    telefono = forms.CharField(
        label="Teléfono",
        max_length=15,
        required=False,
        help_text=(
            "Si ya eres cliente del taller, escribe el teléfono que "
            "registraste para vincular tus vehículos."
        )
    )

    username = forms.CharField(
        label="Nombre de usuario",
        max_length=150
    )

    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput()
    )

    confirmar_password = forms.CharField(
        label="Confirmar contraseña",
        widget=forms.PasswordInput()
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cliente_existente = None

        for campo in self.fields.values():
            campo.widget.attrs["class"] = "form-control"

        self.fields["identificacion"].widget.attrs["inputmode"] = "numeric"
        self.fields["username"].widget.attrs["autocomplete"] = "username"
        self.fields["password"].widget.attrs["autocomplete"] = "new-password"
        self.fields["confirmar_password"].widget.attrs["autocomplete"] = "new-password"

    def clean_identificacion(self):
        identificacion = self.cleaned_data["identificacion"].strip()

        if not identificacion.isdigit() or len(identificacion) not in (10, 13):
            raise forms.ValidationError(
                "La cédula debe tener 10 dígitos y el RUC 13 dígitos, solo números."
            )

        cliente = Cliente.objects.filter(identificacion=identificacion).first()

        if cliente and cliente.usuario_id:
            raise forms.ValidationError(
                "Ya existe una cuenta para esta cédula o RUC. "
                "Inicia sesión con tu usuario o pide ayuda en la recepción del taller."
            )

        self.cliente_existente = cliente
        return identificacion

    def clean_nombre(self):
        return " ".join(self.cleaned_data["nombre"].split())

    def clean_telefono(self):
        return self.cleaned_data["telefono"].strip()

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        Usuario._meta.get_field("username").run_validators(username)

        if Usuario.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                "Este nombre de usuario ya está en uso. Elige otro."
            )

        return username

    def clean(self):
        datos = super().clean()

        password = datos.get("password")
        confirmar = datos.get("confirmar_password")

        if password and confirmar and password != confirmar:
            self.add_error("confirmar_password", "Las contraseñas no coinciden.")

        if password:
            try:
                validate_password(
                    password,
                    Usuario(
                        username=datos.get("username", ""),
                        first_name=datos.get("nombre", "")
                    )
                )
            except forms.ValidationError as error:
                self.add_error("password", error)

        # Si la cédula ya está registrada en el taller, se pide el teléfono
        # guardado para que nadie se apropie de los vehículos de otra persona.
        cliente = self.cliente_existente
        telefono = datos.get("telefono", "")

        if cliente and cliente.telefono and telefono != cliente.telefono:
            self.add_error(
                "telefono",
                "Esta cédula ya está registrada en el taller. Para vincular tus "
                "vehículos escribe el teléfono que diste en la recepción."
            )

        return datos
