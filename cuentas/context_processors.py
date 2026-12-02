from .permisos import es_personal


def personal_aeropuerto(request):
    """Expone `es_personal` a todas las plantillas (menú de gestión del navbar)."""
    return {"es_personal": es_personal(request.user)}
