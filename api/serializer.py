from rest_framework import serializers

from catalogo.models import Aerolinea, Vuelo


class AerolineaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Aerolinea
        fields = ["id", "nombre", "codigo_iata", "pais_origen", "sitio_web", "activa"]


class VueloSerializer(serializers.ModelSerializer):
    aerolinea_nombre = serializers.CharField(source="aerolinea.nombre", read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)

    class Meta:
        model = Vuelo
        fields = [
            "id", "codigo_vuelo", "aerolinea", "aerolinea_nombre", "origen", "destino",
            "fecha_salida", "descripcion", "tarifa", "cupos_disponibles",
            "estado", "estado_display", "activo",
        ]
