from django.urls import path

from . import views

app_name = "catalogo"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("vuelo/<slug:codigo_vuelo>/", views.detalle, name="detalle"),
    path("gestion/", views.gestion, name="gestion"),
    path("gestion/nuevo/", views.crear, name="crear"),
    path("gestion/<slug:codigo_vuelo>/editar/", views.editar, name="editar"),
    path("gestion/<slug:codigo_vuelo>/eliminar/", views.eliminar, name="eliminar"),
    path("gestion/<slug:codigo_vuelo>/reactivar/", views.reactivar, name="reactivar"),
    path("gestion/aerolineas/", views.aerolineas, name="aerolineas"),
    path("gestion/aerolineas/nueva/", views.crear_aerolinea, name="crear_aerolinea"),
    path("gestion/aerolineas/<int:pk>/editar/", views.editar_aerolinea, name="editar_aerolinea"),
    path("gestion/aerolineas/<int:pk>/alternar/", views.alternar_aerolinea, name="alternar_aerolinea"),
]
