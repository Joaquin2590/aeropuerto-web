from django.contrib.auth.decorators import login_required, user_passes_test

from cuentas.permisos import es_personal


def staff_required(view):
    """Exige sesión iniciada y rol de personal (staff o Operador)."""
    return login_required(
        user_passes_test(es_personal, login_url="cuentas:acceso_denegado")(view)
    )
