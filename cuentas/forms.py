import unicodedata

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import PerfilUsuario
from .validators import normalizar_rut, validar_rut

User = get_user_model()


class RegistroForm(UserCreationForm):
    email = forms.EmailField(required=True)
    rut = forms.CharField(max_length=12, help_text="Ej: 12345678-5")
    telefono = forms.CharField(max_length=20, required=False, label="Teléfono")

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.widget.attrs.setdefault("class", "form-control")

    def clean_rut(self):
        rut = normalizar_rut(self.cleaned_data["rut"])
        validar_rut(rut)
        if PerfilUsuario.objects.filter(rut=rut).exists():
            raise forms.ValidationError("Ya existe un usuario con ese RUT.")
        return rut

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            # Todo registro público es Pasajero; el rol de operador lo asigna el admin.
            PerfilUsuario.objects.create(
                user=user,
                rut=self.cleaned_data["rut"],
                telefono=self.cleaned_data["telefono"],
                rol=PerfilUsuario.Rol.PASAJERO,
            )
        return user


def _comparable(texto: str) -> str:
    """'Joaquín  Rodríguez' -> 'joaquin rodriguez' (sin tildes, mayúsculas ni espacios de más)."""
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFKD", texto or "") if not unicodedata.combining(c)
    )
    return " ".join(sin_tildes.casefold().split())


class IngresoRutForm(AuthenticationForm):
    """Ingreso con nombre, contraseña y RUT.

    En "Nombre" se puede escribir el nombre completo (Joaquín Rodríguez) o el nombre
    de usuario. El RUT debe coincidir con el del perfil (acepta con o sin puntos).
    """

    rut = forms.CharField(label="RUT", max_length=12)
    field_order = ["username", "password", "rut"]
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Revisa tu nombre, contraseña y RUT.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Nombre"
        self.fields["username"].widget.attrs.update({"placeholder": "Ej: Joaquín Rodríguez"})
        self.fields["rut"].widget.attrs.update({"placeholder": "Ej: 21675169-8"})

    def clean(self):
        nombre = self.cleaned_data.get("username") or ""
        rut = normalizar_rut(self.cleaned_data.get("rut", ""))
        perfil = PerfilUsuario.objects.select_related("user").filter(rut=rut).first()
        if perfil:
            user = perfil.user
            validos = {_comparable(user.get_username()), _comparable(user.get_full_name())}
            if _comparable(nombre) in validos:
                # Se autentica con el nombre de usuario real de esa cuenta.
                self.cleaned_data["username"] = user.get_username()
        return super().clean()

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        perfil = PerfilUsuario.objects.filter(user=user).first()
        if perfil is None or perfil.rut != normalizar_rut(self.cleaned_data.get("rut", "")):
            raise self.get_invalid_login_error()
