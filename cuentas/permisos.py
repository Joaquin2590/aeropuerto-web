"""Reglas de acceso por rol para el backoffice.

Personal = usuario activo que es staff de Django (admin) O que tiene el rol
Operador en su PerfilUsuario. Así el rol del modelo realmente controla el acceso.
"""
from .models import PerfilUsuario


def es_personal(user) -> bool:
    if not (user.is_authenticated and user.is_active):
        return False
    if user.is_staff:
        return True
    return PerfilUsuario.objects.filter(user=user, rol=PerfilUsuario.Rol.OPERADOR).exists()
