from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from catalogo.models import Aerolinea, Vuelo
from cuentas.models import PerfilUsuario

AEROLINEAS = [
    ("LATAM Airlines", "LA", "Chile", "https://www.latamairlines.com"),
    ("SKY Airline", "H2", "Chile", "https://www.skyairline.com"),
    ("JetSMART", "JA", "Chile", "https://jetsmart.com"),
    ("Aerolíneas Argentinas", "AR", "Argentina", "https://www.aerolineas.com.ar"),
]

# código, aerolínea (IATA), origen, destino, días desde hoy, tarifa, cupos, estado, descripción
VUELOS = [
    # El orden importa: la foto de cada vuelo es imagen/viajes-N.png (N = posición en esta lista).
    ("LA800", "LA", "Santiago", "Guadalajara", 3, 125000, 40, "PRG", "Vuelo a Guadalajara, cuna del mariachi y el tequila."),
    ("LA532", "LA", "Lima", "Santiago", 4, 98000, 25, "PRG", "Llegada a Santiago con la cordillera de fondo."),
    ("H2305", "H2", "Santiago", "Medellín", 5, 89000, 30, "PRG", "Puerta de entrada a Guatapé y sus embalses."),
    ("H2121", "H2", "Santiago", "Las Vegas", 2, 54000, 12, "EMB", "Entretenimiento y luces en el desierto de Nevada."),
    ("JA402", "JA", "Santiago", "Nueva York", 6, 47000, 50, "PRG", "La Gran Manzana y la Estatua de la Libertad."),
    ("JA250", "JA", "Santiago", "Isla de Pascua", 10, 310000, 8, "RET", "Vuelo con demora por condiciones climáticas."),
    ("AR1161", "AR", "Santiago", "Cochabamba", 7, 72000, 20, "PRG", "Ciudad de Bolivia, con su Cristo de la Concordia."),
    ("LA601", "LA", "Santiago", "Madrid", 8, 165000, 5, "PRG", "Capital de España y su emblemático Palacio de Cibeles."),
    ("H2777", "H2", "Santiago", "París", 9, 78000, 0, "CAN", "Vuelo cancelado por mantenimiento."),
]

# Grupos con permisos: "Pasajeros" solo puede leer; "Operadores" hace CRUD completo.
GRUPOS = {
    "Pasajeros": ["view_vuelo", "view_aerolinea"],
    "Operadores": [
        "view_vuelo", "add_vuelo", "change_vuelo", "delete_vuelo",
        "view_aerolinea", "add_aerolinea", "change_aerolinea", "delete_aerolinea",
    ],
}


class Command(BaseCommand):
    help = "Carga aerolíneas, vuelos y usuarios de prueba (se puede ejecutar varias veces)."

    def handle(self, *args, **options):
        aerolineas = {}
        for nombre, iata, pais, web in AEROLINEAS:
            obj, _ = Aerolinea.objects.update_or_create(
                codigo_iata=iata,
                defaults={"nombre": nombre, "pais_origen": pais, "sitio_web": web, "activa": True},
            )
            aerolineas[iata] = obj

        imagenes = sorted(Path(settings.BASE_DIR, "imagen").glob("viajes-*.png"))
        ahora = timezone.now().replace(minute=0, second=0, microsecond=0)

        for i, (codigo, iata, origen, destino, dias, tarifa, cupos, estado, desc) in enumerate(VUELOS):
            vuelo, creado = Vuelo.objects.update_or_create(
                codigo_vuelo=codigo,
                defaults={
                    "aerolinea": aerolineas[iata], "origen": origen, "destino": destino,
                    "fecha_salida": ahora + timedelta(days=dias, hours=i),
                    "descripcion": desc, "tarifa": tarifa, "cupos_disponibles": cupos,
                    "estado": estado, "activo": True,
                },
            )
            if imagenes and not vuelo.imagen:
                origen_img = imagenes[i % len(imagenes)]
                vuelo.imagen.save(f"{codigo}.jpg", ContentFile(origen_img.read_bytes()), save=True)

        grupos = {}
        for nombre, codenames in GRUPOS.items():
            grupo, _ = Group.objects.get_or_create(name=nombre)
            grupo.permissions.set(
                Permission.objects.filter(content_type__app_label="catalogo", codename__in=codenames)
            )
            grupos[nombre] = grupo

        User = get_user_model()
        admin, nuevo = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@aeroconecta.cl", "is_staff": True, "is_superuser": True},
        )
        if nuevo:
            admin.set_password("Admin12345!")
            admin.save()
        PerfilUsuario.objects.get_or_create(
            user=admin,
            defaults={"rut": "11111111-1", "telefono": "+56911111111", "rol": PerfilUsuario.Rol.OPERADOR},
        )

        usuario, nuevo = User.objects.get_or_create(
            username="usuario", defaults={"email": "usuario@aeroconecta.cl"},
        )
        if nuevo:
            usuario.set_password("Usuario12345!")
        usuario.first_name = "Joaquín"
        usuario.last_name = "Rodríguez"
        usuario.save()
        usuario.groups.add(grupos["Pasajeros"])  # sin privilegios
        # update_or_create: si el perfil ya existe cambia el RUT; si no existe, lo crea.
        PerfilUsuario.objects.update_or_create(
            user=usuario,
            defaults={"rut": "21675169-8", "telefono": "+56922222222", "rol": PerfilUsuario.Rol.PASAJERO},
        )

        self.stdout.write(self.style.SUCCESS(
            f"Listo: {Aerolinea.objects.count()} aerolíneas, {Vuelo.objects.count()} vuelos, "
            "usuarios 'admin' y 'usuario'."
        ))
