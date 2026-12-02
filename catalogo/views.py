from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .decorators import staff_required
from .forms import AerolineaForm, VueloForm
from .models import Aerolinea, Vuelo

ORDENES = {
    "fecha": "fecha_salida",
    "tarifa": "tarifa",
    "-tarifa": "-tarifa",
    "destino": "destino",
}


def lista(request):
    """R: catálogo público con búsqueda Q, filtros, orden y paginación."""
    vuelos = Vuelo.objects.select_related("aerolinea").filter(
        activo=True, aerolinea__activa=True
    )

    q = request.GET.get("q", "").strip()
    if q:
        vuelos = vuelos.filter(
            Q(codigo_vuelo__icontains=q)
            | Q(origen__icontains=q)
            | Q(destino__icontains=q)
            | Q(descripcion__icontains=q)
        )

    aerolinea = request.GET.get("aerolinea", "")
    if aerolinea.isdigit():
        vuelos = vuelos.filter(aerolinea_id=int(aerolinea))

    estado = request.GET.get("estado", "")
    if estado in Vuelo.Estado.values:
        vuelos = vuelos.filter(estado=estado)

    orden = request.GET.get("orden", "fecha")
    vuelos = vuelos.order_by(ORDENES.get(orden, "fecha_salida"))

    page = Paginator(vuelos, 6).get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "catalogo/lista.html", {
        "page": page,
        "aerolineas": Aerolinea.objects.filter(activa=True),
        "estados": Vuelo.Estado.choices,
        "q": q,
        "aerolinea_sel": aerolinea,
        "estado_sel": estado,
        "orden_sel": orden,
        "querystring": params.urlencode(),
    })


def detalle(request, codigo_vuelo):
    vuelo = get_object_or_404(
        Vuelo.objects.select_related("aerolinea"),
        codigo_vuelo=codigo_vuelo,
        activo=True,
    )
    return render(request, "catalogo/detalle.html", {"vuelo": vuelo})


# ---------------- Backoffice (solo personal: staff u Operador) ----------------

@staff_required
def gestion(request):
    vuelos = Vuelo.objects.select_related("aerolinea").order_by("-activo", "fecha_salida")
    return render(request, "catalogo/gestion.html", {"vuelos": vuelos})


@staff_required
def crear(request):
    if request.method == "POST":
        form = VueloForm(request.POST, request.FILES)
        if form.is_valid():
            vuelo = form.save()
            messages.success(request, f"Vuelo {vuelo.codigo_vuelo} creado correctamente.")
            return redirect("catalogo:gestion")
    else:
        form = VueloForm()
    return render(request, "catalogo/form.html", {
        "form": form,
        "titulo": "Nuevo vuelo",
        "volver": reverse("catalogo:gestion"),
    })


@staff_required
def editar(request, codigo_vuelo):
    vuelo = get_object_or_404(Vuelo, codigo_vuelo=codigo_vuelo)
    if request.method == "POST":
        form = VueloForm(request.POST, request.FILES, instance=vuelo)
        if form.is_valid():
            form.save()
            messages.success(request, f"Vuelo {vuelo.codigo_vuelo} actualizado.")
            return redirect("catalogo:gestion")
    else:
        form = VueloForm(instance=vuelo)
    return render(request, "catalogo/form.html", {
        "form": form,
        "titulo": f"Editar vuelo {vuelo.codigo_vuelo}",
        "volver": reverse("catalogo:gestion"),
    })


@staff_required
def eliminar(request, codigo_vuelo):
    """D: pantalla de confirmación previa + baja lógica (activo=False)."""
    vuelo = get_object_or_404(Vuelo, codigo_vuelo=codigo_vuelo, activo=True)
    if request.method == "POST":
        vuelo.activo = False
        vuelo.save(update_fields=["activo"])
        messages.warning(request, f"Vuelo {vuelo.codigo_vuelo} dado de baja.")
        return redirect("catalogo:gestion")
    return render(request, "catalogo/confirmar_eliminar.html", {"vuelo": vuelo})


@staff_required
@require_POST
def reactivar(request, codigo_vuelo):
    vuelo = get_object_or_404(Vuelo, codigo_vuelo=codigo_vuelo, activo=False)
    vuelo.activo = True
    vuelo.save(update_fields=["activo"])
    messages.success(request, f"Vuelo {vuelo.codigo_vuelo} reactivado.")
    return redirect("catalogo:gestion")


# ---------------- Aerolíneas (entidad de contexto) desde el sitio ----------------

@staff_required
def aerolineas(request):
    lista_aerolineas = Aerolinea.objects.annotate(
        vuelos_vigentes=Count("vuelos", filter=Q(vuelos__activo=True))
    ).order_by("nombre")
    return render(request, "catalogo/aerolineas.html", {"aerolineas": lista_aerolineas})


@staff_required
def crear_aerolinea(request):
    if request.method == "POST":
        form = AerolineaForm(request.POST)
        if form.is_valid():
            aerolinea = form.save()
            messages.success(request, f"Aerolínea {aerolinea.nombre} creada.")
            return redirect("catalogo:aerolineas")
    else:
        form = AerolineaForm()
    return render(request, "catalogo/form.html", {
        "form": form,
        "titulo": "Nueva aerolínea",
        "volver": reverse("catalogo:aerolineas"),
    })


@staff_required
def editar_aerolinea(request, pk):
    aerolinea = get_object_or_404(Aerolinea, pk=pk)
    if request.method == "POST":
        form = AerolineaForm(request.POST, instance=aerolinea)
        if form.is_valid():
            form.save()
            messages.success(request, f"Aerolínea {aerolinea.nombre} actualizada.")
            return redirect("catalogo:aerolineas")
    else:
        form = AerolineaForm(instance=aerolinea)
    return render(request, "catalogo/form.html", {
        "form": form,
        "titulo": f"Editar aerolínea {aerolinea.nombre}",
        "volver": reverse("catalogo:aerolineas"),
    })


@staff_required
@require_POST
def alternar_aerolinea(request, pk):
    """Baja lógica (activa=False / True). No se borra: los vuelos la referencian con PROTECT."""
    aerolinea = get_object_or_404(Aerolinea, pk=pk)
    if aerolinea.activa:
        vigentes = aerolinea.vuelos.filter(activo=True).count()
        if vigentes:
            messages.error(
                request,
                f"No se puede desactivar {aerolinea.nombre}: tiene {vigentes} vuelo(s) "
                "vigente(s). Da de baja esos vuelos primero.",
            )
            return redirect("catalogo:aerolineas")
        aerolinea.activa = False
        messages.warning(request, f"{aerolinea.nombre} desactivada.")
    else:
        aerolinea.activa = True
        messages.success(request, f"{aerolinea.nombre} reactivada.")
    aerolinea.save(update_fields=["activa"])
    return redirect("catalogo:aerolineas")
