# paginas/tests.py
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.urls import reverse


class PruebasPaginaInicio(SimpleTestCase):
    def test_url_existe_en_ubicacion_correcta(self):
        respuesta = self.client.get("/")
        self.assertEqual(respuesta.status_code, 200)

    def test_vista_inicio(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "inicio.html")
        self.assertContains(respuesta, "Periódico")


class PruebasSaludo(TestCase):
    # Reto 2.14: la edad en el saludo, solo si el usuario la tiene.
    def test_saludo_con_edad(self):
        maria = get_user_model().objects.create_user(
            username="maria", password="Clave-segura-2026", edad=20
        )
        self.client.force_login(maria)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Hola, maria (20 años).")

    def test_saludo_sin_edad(self):
        luis = get_user_model().objects.create_user(
            username="luis", password="Clave-segura-2026"
        )
        self.client.force_login(luis)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Hola, luis.")
        self.assertNotContains(respuesta, "años")
