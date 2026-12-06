# articulos/tests.py
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Articulo, Comentario


class PruebasArticulos(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.autora = Usuario.objects.create_user(
            username="autora", email="autora@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.otro = Usuario.objects.create_user(
            username="otro", email="otro@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.articulo = Articulo.objects.create(
            titulo="Un buen título", cuerpo="Texto del artículo.", autor=cls.autora
        )

    def test_modelo(self):
        self.assertEqual(str(self.articulo), "Un buen título")
        self.assertEqual(
            self.articulo.get_absolute_url(), f"/articulos/{self.articulo.pk}/"
        )

    def test_lista_publica(self):
        respuesta = self.client.get(reverse("articulo_lista"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "articulos/lista.html")
        self.assertContains(respuesta, "Un buen título")

    def test_detalle_publico(self):
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Texto del artículo.")
        self.assertNotContains(respuesta, "Editar")

    def test_crear_requiere_sesion(self):
        respuesta = self.client.get(reverse("articulo_nuevo"))
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next={reverse('articulo_nuevo')}"
        )

    def test_crear_asigna_autor(self):
        self.client.force_login(self.otro)
        respuesta = self.client.post(
            reverse("articulo_nuevo"), {"titulo": "Nuevo", "cuerpo": "Hola."}
        )
        nuevo = Articulo.objects.get(titulo="Nuevo")
        self.assertRedirects(respuesta, nuevo.get_absolute_url())
        self.assertEqual(nuevo.autor, self.otro)

    def test_autor_puede_editar(self):
        self.client.force_login(self.autora)
        respuesta = self.client.post(
            reverse("articulo_editar", args=[self.articulo.pk]),
            {"titulo": "Título corregido", "cuerpo": "Texto del artículo."},
        )
        self.assertRedirects(respuesta, self.articulo.get_absolute_url())
        self.articulo.refresh_from_db()
        self.assertEqual(self.articulo.titulo, "Título corregido")

    def test_otro_usuario_no_puede_editar(self):
        self.client.force_login(self.otro)
        respuesta = self.client.get(reverse("articulo_editar", args=[self.articulo.pk]))
        self.assertEqual(respuesta.status_code, 403)

    def test_otro_usuario_no_puede_eliminar(self):
        self.client.force_login(self.otro)
        respuesta = self.client.post(
            reverse("articulo_eliminar", args=[self.articulo.pk])
        )
        self.assertEqual(respuesta.status_code, 403)
        self.assertTrue(Articulo.objects.filter(pk=self.articulo.pk).exists())

    def test_autor_puede_eliminar(self):
        self.client.force_login(self.autora)
        respuesta = self.client.post(
            reverse("articulo_eliminar", args=[self.articulo.pk])
        )
        self.assertRedirects(respuesta, reverse("articulo_lista"))
        self.assertFalse(Articulo.objects.filter(pk=self.articulo.pk).exists())

    def test_pagina_403_propia(self):
        self.client.force_login(self.otro)
        respuesta = self.client.get(reverse("articulo_editar", args=[self.articulo.pk]))
        self.assertTemplateUsed(respuesta, "403.html")
        self.assertContains(respuesta, "Acceso denegado", status_code=403)


class PruebasComentarios(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.autora = Usuario.objects.create_user(
            username="autora", email="autora@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.lector = Usuario.objects.create_user(
            username="lector", email="lector@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.articulo = Articulo.objects.create(
            titulo="Un buen título", cuerpo="Texto del artículo.", autor=cls.autora
        )
        cls.comentario = Comentario.objects.create(
            articulo=cls.articulo, comentario="Muy interesante.", autor=cls.lector
        )
        cls.url_comentar = reverse("articulo_comentar", args=[cls.articulo.pk])

    def test_modelo(self):
        self.assertEqual(str(self.comentario), "Muy interesante.")
        self.assertEqual(self.articulo.comentarios.count(), 1)

    def test_detalle_muestra_comentarios(self):
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertContains(respuesta, "Comentarios (1)")
        self.assertContains(respuesta, "Muy interesante.")
        self.assertContains(respuesta, "Inicia sesión")

    def test_comentar_requiere_sesion(self):
        respuesta = self.client.post(self.url_comentar, {"comentario": "Hola."})
        self.assertRedirects(respuesta, f"{reverse('login')}?next={self.url_comentar}")
        self.assertEqual(Comentario.objects.count(), 1)

    def test_comentar(self):
        self.client.force_login(self.autora)
        respuesta = self.client.post(self.url_comentar, {"comentario": "¡Gracias!"})
        self.assertRedirects(respuesta, self.articulo.get_absolute_url())
        nuevo = Comentario.objects.get(comentario="¡Gracias!")
        self.assertEqual(nuevo.autor, self.autora)
        self.assertEqual(nuevo.articulo, self.articulo)

    def test_comentario_vacio(self):
        self.client.force_login(self.autora)
        respuesta = self.client.post(self.url_comentar, {"comentario": ""})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Este campo es obligatorio")
        self.assertEqual(Comentario.objects.count(), 1)

    def test_comentar_solo_por_post(self):
        self.client.force_login(self.autora)
        respuesta = self.client.get(self.url_comentar)
        self.assertEqual(respuesta.status_code, 405)

    def test_admin_con_comentarios_inline(self):
        jefa = get_user_model().objects.create_superuser(
            username="jefa", email="jefa@ejemplo.mx", password="Clave-segura-2026"
        )
        self.client.force_login(jefa)
        respuesta = self.client.get(
            reverse("admin:articulos_articulo_change", args=[self.articulo.pk])
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Muy interesante.")
        self.assertContains(respuesta, "comentarios-TOTAL_FORMS")


class PruebasRetos(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.autora = Usuario.objects.create_user(
            username="autora", email="autora@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.lector = Usuario.objects.create_user(
            username="lector", email="lector@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.articulo = Articulo.objects.create(
            titulo="Un buen título", cuerpo="Texto del artículo.", autor=cls.autora
        )
        cls.ajeno = Articulo.objects.create(
            titulo="Artículo del lector", cuerpo="Otro texto.", autor=cls.lector
        )
        cls.comentario = Comentario.objects.create(
            articulo=cls.articulo, comentario="Muy interesante.", autor=cls.lector
        )
        cls.url_eliminar_comentario = reverse(
            "comentario_eliminar", args=[cls.comentario.pk]
        )

    # "Mis artículos" (reto 2.18)
    def test_mis_articulos_requiere_sesion(self):
        respuesta = self.client.get(reverse("articulo_mios"))
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next={reverse('articulo_mios')}"
        )

    def test_mis_articulos_solo_los_propios(self):
        self.client.force_login(self.autora)
        respuesta = self.client.get(reverse("articulo_mios"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Mis artículos")
        self.assertContains(respuesta, "Un buen título")
        self.assertNotContains(respuesta, "Artículo del lector")

    # Número de comentarios (reto 2.19)
    def test_numero_de_comentarios_en_la_lista(self):
        Comentario.objects.create(
            articulo=self.articulo, comentario="Otro más.", autor=self.autora
        )
        respuesta = self.client.get(reverse("articulo_lista"))
        self.assertContains(respuesta, "2 comentarios")
        self.assertContains(respuesta, "0 comentarios")

    def test_un_comentario_en_singular(self):
        respuesta = self.client.get(reverse("articulo_lista"))
        self.assertContains(respuesta, "1 comentario\n")

    # Eliminar comentario propio (reto 2.19)
    def test_autor_del_comentario_puede_eliminarlo(self):
        self.client.force_login(self.lector)
        self.assertEqual(self.client.get(self.url_eliminar_comentario).status_code, 200)
        respuesta = self.client.post(self.url_eliminar_comentario)
        self.assertRedirects(respuesta, self.articulo.get_absolute_url())
        self.assertFalse(Comentario.objects.filter(pk=self.comentario.pk).exists())

    def test_otro_usuario_no_puede_eliminar_el_comentario(self):
        self.client.force_login(self.autora)
        respuesta = self.client.post(self.url_eliminar_comentario)
        self.assertEqual(respuesta.status_code, 403)
        self.assertTrue(Comentario.objects.filter(pk=self.comentario.pk).exists())

    def test_eliminar_comentario_requiere_sesion(self):
        respuesta = self.client.post(self.url_eliminar_comentario)
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next={self.url_eliminar_comentario}"
        )
        self.assertTrue(Comentario.objects.filter(pk=self.comentario.pk).exists())

    def test_enlace_eliminar_solo_para_el_autor_del_comentario(self):
        self.client.force_login(self.autora)
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertNotContains(respuesta, self.url_eliminar_comentario)
        self.client.force_login(self.lector)
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertContains(respuesta, self.url_eliminar_comentario)
