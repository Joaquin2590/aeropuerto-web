from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from catalogo.models import Aerolinea
from cuentas.models import PerfilUsuario


class AerolineasYRolesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("poblar_datos", verbosity=0)
        User = get_user_model()
        operador = User.objects.create_user("operador", password="Operador12345!")
        PerfilUsuario.objects.create(user=operador, rut="22222222-2", rol=PerfilUsuario.Rol.OPERADOR)
        pasajero = User.objects.create_user("pasajero", password="Pasajero12345!")
        PerfilUsuario.objects.create(user=pasajero, rut="33333333-3", rol=PerfilUsuario.Rol.PASAJERO)

    def login_operador(self):
        self.client.login(username="operador", password="Operador12345!")

    def test_operador_sin_staff_accede_a_gestion(self):
        self.login_operador()
        self.assertEqual(self.client.get(reverse("catalogo:aerolineas")).status_code, 200)

    def test_pasajero_no_accede_a_backoffice(self):
        self.client.login(username="pasajero", password="Pasajero12345!")
        r = self.client.get(reverse("catalogo:aerolineas"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("acceso-denegado", r.url)

    def test_crear_aerolinea_normaliza_datos(self):
        self.login_operador()
        r = self.client.post(reverse("catalogo:crear_aerolinea"), {
            "nombre": "  Copa   Airlines ", "codigo_iata": "cm",
            "pais_origen": "Panamá", "sitio_web": "", "activa": "on",
        })
        self.assertRedirects(r, reverse("catalogo:aerolineas"))
        self.assertEqual(Aerolinea.objects.get(codigo_iata="CM").nombre, "Copa Airlines")

    def test_codigo_iata_duplicado_se_rechaza(self):
        self.login_operador()
        r = self.client.post(reverse("catalogo:crear_aerolinea"), {
            "nombre": "Otra Aerolínea", "codigo_iata": "la",
            "pais_origen": "Chile", "sitio_web": "", "activa": "on",
        })
        self.assertEqual(r.status_code, 200)
        self.assertIn("codigo_iata", r.context["form"].errors)

    def test_no_desactivar_aerolinea_con_vuelos_vigentes(self):
        self.login_operador()
        latam = Aerolinea.objects.get(codigo_iata="LA")
        self.client.post(reverse("catalogo:alternar_aerolinea", args=[latam.pk]))
        latam.refresh_from_db()
        self.assertTrue(latam.activa)

    def test_desactivar_y_reactivar_aerolinea_sin_vuelos(self):
        self.login_operador()
        copa = Aerolinea.objects.create(nombre="Copa", codigo_iata="CM", pais_origen="Panamá")
        url = reverse("catalogo:alternar_aerolinea", args=[copa.pk])
        self.client.post(url)
        copa.refresh_from_db()
        self.assertFalse(copa.activa)
        self.client.post(url)
        copa.refresh_from_db()
        self.assertTrue(copa.activa)

    def test_editar_aerolinea(self):
        self.login_operador()
        latam = Aerolinea.objects.get(codigo_iata="LA")
        r = self.client.post(reverse("catalogo:editar_aerolinea", args=[latam.pk]), {
            "nombre": "LATAM Airlines Chile", "codigo_iata": "LA",
            "pais_origen": "Chile", "sitio_web": "https://www.latamairlines.com", "activa": "on",
        })
        self.assertRedirects(r, reverse("catalogo:aerolineas"))
        latam.refresh_from_db()
        self.assertEqual(latam.nombre, "LATAM Airlines Chile")
