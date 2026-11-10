from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import PerfilUsuario


class LoginConRutTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            "usuario", password="Usuario12345!", first_name="Joaquín", last_name="Rodríguez"
        )
        PerfilUsuario.objects.create(user=user, rut="21675169-8")

    def _login(self, nombre="Joaquín Rodríguez", rut="21675169-8", clave="Usuario12345!"):
        return self.client.post(
            reverse("cuentas:login"), {"username": nombre, "password": clave, "rut": rut}
        )

    def test_login_con_nombre_completo(self):
        self.assertEqual(self._login().status_code, 302)

    def test_login_ignora_tildes_y_mayusculas(self):
        self.assertEqual(self._login(nombre="joaquin RODRIGUEZ").status_code, 302)

    def test_login_con_rut_con_puntos(self):
        self.assertEqual(self._login(rut="21.675.169-8").status_code, 302)

    def test_nombre_de_usuario_sigue_funcionando(self):
        self.assertEqual(self._login(nombre="usuario").status_code, 302)

    def test_nombre_incorrecto_no_entra(self):
        self.assertEqual(self._login(nombre="Pedro Pérez").status_code, 200)

    def test_rut_incorrecto_no_entra(self):
        self.assertEqual(self._login(rut="11111111-1").status_code, 200)

    def test_clave_incorrecta_no_entra(self):
        self.assertEqual(self._login(clave="mala").status_code, 200)

    def test_sin_rut_no_entra(self):
        self.assertEqual(self._login(rut="").status_code, 200)
