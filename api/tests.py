from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.urls import reverse
from rest_framework.test import APITestCase

from catalogo.models import Aerolinea, Vuelo


class APIVuelosTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("poblar_datos", verbosity=0)
        User = get_user_model()
        from django.contrib.auth.models import Group
        operador = User.objects.create_user("api_operador", password="Operador12345!")
        operador.groups.add(Group.objects.get(name="Operadores"))

    def token(self, username, password):
        r = self.client.post(
            reverse("api:token_obtain"),
            {"username": username, "password": password},
            format="json",
        )
        return r.data["access"]

    def autenticar(self, username, password):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token(username, password)}")

    def datos_vuelo(self, codigo):
        return {
            "codigo_vuelo": codigo,
            "aerolinea": Aerolinea.objects.get(codigo_iata="LA").pk,
            "origen": "Santiago", "destino": "Lima",
            "fecha_salida": "2030-01-10T10:00:00-03:00",
            "descripcion": "Prueba", "tarifa": 50000, "cupos_disponibles": 10,
            "estado": "PRG",
        }

    def test_sin_token_se_deniega(self):
        self.assertEqual(self.client.get(reverse("api:vuelo-list")).status_code, 401)

    def test_pasajero_puede_leer(self):
        self.autenticar("usuario", "Usuario12345!")
        self.assertEqual(self.client.get(reverse("api:vuelo-list")).status_code, 200)

    def test_pasajero_no_puede_crear(self):
        self.autenticar("usuario", "Usuario12345!")
        r = self.client.post(reverse("api:vuelo-list"), self.datos_vuelo("PAS1"), format="json")
        self.assertEqual(r.status_code, 403)
        self.assertFalse(Vuelo.objects.filter(codigo_vuelo="PAS1").exists())

    def test_operador_crud_completo(self):
        self.autenticar("api_operador", "Operador12345!")
        r = self.client.post(reverse("api:vuelo-list"), self.datos_vuelo("CRUD1"), format="json")
        self.assertEqual(r.status_code, 201)
        url = reverse("api:vuelo-detail", args=[r.data["id"]])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.patch(url, {"tarifa": 99999}, format="json").status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Vuelo.objects.filter(codigo_vuelo="CRUD1").exists())
