from rest_framework import viewsets
from rest_framework.permissions import DjangoModelPermissions, IsAuthenticated

from catalogo.models import Aerolinea, Vuelo

from .serializers import AerolineaSerializer, VueloSerializer

# IsAuthenticated: exige token JWT válido (401 si falta).
# DjangoModelPermissions: GET solo requiere login; POST/PUT/PATCH/DELETE exigen
# los permisos add/change/delete del grupo del usuario (403 si no los tiene).


class AerolineaViewSet(viewsets.ModelViewSet):
    queryset = Aerolinea.objects.all()
    serializer_class = AerolineaSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]


class VueloViewSet(viewsets.ModelViewSet):
    queryset = Vuelo.objects.select_related("aerolinea").order_by("fecha_salida")
    serializer_class = VueloSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
