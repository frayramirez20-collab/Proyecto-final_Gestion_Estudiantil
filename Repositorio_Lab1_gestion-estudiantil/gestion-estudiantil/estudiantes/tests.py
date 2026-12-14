from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Carnet, Carrera, Estudiante, Inscripcion, Materia


class BaseTest(TestCase):
    """Crea un usuario con sesión iniciada y datos base."""

    def setUp(self):
        get_user_model().objects.create_user("tester", password="clave12345")
        self.client.login(username="tester", password="clave12345")
        self.carrera = Carrera.objects.create(nombre="Ingeniería en Sistemas")
        self.otra_carrera = Carrera.objects.create(nombre="Administración")
        self.materia = Materia.objects.create(codigo="PRG101", nombre="Programación I", carrera=self.carrera)
        self.materia_otra = Materia.objects.create(codigo="ADM101", nombre="Administración I", carrera=self.otra_carrera)
        self.estudiante = Estudiante.objects.create(
            nombre="Luis", apellido="López", correo="luis@example.com", carrera=self.carrera)
        Carnet.objects.create(estudiante=self.estudiante, codigo="L002")


class AccesoTests(BaseTest):
    def test_paginas_exigen_login(self):
        self.client.logout()
        for nombre in ["inicio", "carreras_lista", "materias_lista", "reportes",
                       "exportar_estudiantes_csv", "exportar_notas_csv", "estudiante_crear"]:
            respuesta = self.client.get(reverse(nombre))
            self.assertEqual(respuesta.status_code, 302, nombre)
            self.assertIn(reverse("login"), respuesta.url)

    def test_login_correcto_y_logout(self):
        self.client.logout()
        r = self.client.post(reverse("login"), {"username": "tester", "password": "clave12345"})
        self.assertRedirects(r, reverse("inicio"))
        self.client.post(reverse("logout"))
        self.assertEqual(self.client.get(reverse("inicio")).status_code, 302)

    def test_login_incorrecto(self):
        self.client.logout()
        r = self.client.post(reverse("login"), {"username": "tester", "password": "mala"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "incorrectos")


class EstudianteTests(BaseTest):
    def test_inicio_responde(self):
        self.assertEqual(self.client.get(reverse("inicio")).status_code, 200)

    def test_registro_estudiante_y_carnet(self):
        r = self.client.post(reverse("estudiante_crear"), {
            "nombre": "Ana", "apellido": "Pérez", "correo": "ana@example.com",
            "carrera": self.carrera.pk, "codigo_carnet": "A001"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Carnet.objects.get(estudiante__correo="ana@example.com").codigo, "A001")

    def test_carnet_duplicado_rechazado(self):
        r = self.client.post(reverse("estudiante_crear"), {
            "nombre": "Ana", "apellido": "Pérez", "correo": "ana@example.com",
            "carrera": self.carrera.pk, "codigo_carnet": "l002"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "ya está registrado")
        self.assertEqual(Estudiante.objects.count(), 1)

    def test_correo_duplicado_rechazado(self):
        r = self.client.post(reverse("estudiante_crear"), {
            "nombre": "X", "apellido": "Y", "correo": "luis@example.com",
            "carrera": self.carrera.pk, "codigo_carnet": "Z999"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Estudiante.objects.count(), 1)

    def test_busqueda_por_carnet(self):
        self.assertContains(self.client.get(reverse("inicio"), {"q": "L002"}), "Luis")

    def test_filtro_por_carrera(self):
        r = self.client.get(reverse("inicio"), {"carrera": self.otra_carrera.pk})
        self.assertNotContains(r, "luis@example.com")

    def test_editar_estudiante(self):
        r = self.client.post(reverse("estudiante_editar", args=[self.estudiante.pk]), {
            "nombre": "Luis Miguel", "apellido": "López", "correo": "luis@example.com",
            "carrera": self.carrera.pk, "codigo_carnet": "L002"})
        self.assertEqual(r.status_code, 302)
        self.estudiante.refresh_from_db()
        self.assertEqual(self.estudiante.nombre, "Luis Miguel")

    def test_eliminar_estudiante(self):
        url = reverse("estudiante_eliminar", args=[self.estudiante.pk])
        self.assertEqual(self.client.get(url).status_code, 200)  # pantalla de confirmación
        self.client.post(url)
        self.assertEqual(Estudiante.objects.count(), 0)
        self.assertEqual(Carnet.objects.count(), 0)

    def test_paginacion(self):
        for n in range(15):
            Estudiante.objects.create(nombre=f"N{n}", apellido="Z", correo=f"n{n}@x.com", carrera=self.carrera)
        r = self.client.get(reverse("inicio"))
        self.assertEqual(len(r.context["estudiantes"]), 10)
        self.assertEqual(len(self.client.get(reverse("inicio"), {"page": 2}).context["estudiantes"]), 6)


class CarreraMateriaTests(BaseTest):
    def test_no_elimina_carrera_con_estudiantes(self):
        self.client.post(reverse("carrera_eliminar", args=[self.carrera.pk]))
        self.assertTrue(Carrera.objects.filter(pk=self.carrera.pk).exists())

    def test_elimina_carrera_vacia(self):
        vacia = Carrera.objects.create(nombre="Vacía")
        self.client.post(reverse("carrera_eliminar", args=[vacia.pk]))
        self.assertFalse(Carrera.objects.filter(pk=vacia.pk).exists())

    def test_crear_materia_codigo_en_mayusculas(self):
        self.client.post(reverse("materia_crear"), {
            "codigo": " bdd101 ", "nombre": "Bases de Datos", "carrera": self.carrera.pk, "unidades_valorativas": 4})
        self.assertTrue(Materia.objects.filter(codigo="BDD101").exists())

    def test_uv_fuera_de_rango(self):
        r = self.client.post(reverse("materia_crear"), {
            "codigo": "X1", "nombre": "X", "carrera": self.carrera.pk, "unidades_valorativas": 99})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Materia.objects.filter(codigo="X1").exists())

    def test_no_elimina_materia_con_inscripciones(self):
        Inscripcion.objects.create(estudiante=self.estudiante, materia=self.materia, ciclo="2026-I")
        self.client.post(reverse("materia_eliminar", args=[self.materia.pk]))
        self.assertTrue(Materia.objects.filter(pk=self.materia.pk).exists())

    def test_listado_materias_con_filtro(self):
        r = self.client.get(reverse("materias_lista"), {"carrera": self.carrera.pk})
        self.assertContains(r, "PRG101")
        self.assertNotContains(r, "ADM101")


class InscripcionTests(BaseTest):
    def inscribir(self, **extra):
        datos = {"materia": self.materia.pk, "ciclo": "2026-I", "nota": ""}
        datos.update(extra)
        return self.client.post(reverse("inscripcion_crear", args=[self.estudiante.pk]), datos)

    def test_inscribir_materia_de_su_carrera(self):
        self.assertEqual(self.inscribir().status_code, 302)
        self.assertEqual(Inscripcion.objects.count(), 1)

    def test_no_permite_materia_de_otra_carrera(self):
        r = self.inscribir(materia=self.materia_otra.pk)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Inscripcion.objects.count(), 0)

    def test_no_permite_duplicado_en_mismo_ciclo(self):
        self.inscribir()
        r = self.inscribir(ciclo="2026-i")
        self.assertContains(r, "ya está inscrito")
        self.assertEqual(Inscripcion.objects.count(), 1)

    def test_permite_misma_materia_en_otro_ciclo(self):
        self.inscribir()
        self.inscribir(ciclo="2026-II")
        self.assertEqual(Inscripcion.objects.count(), 2)

    def test_formato_de_ciclo_invalido(self):
        self.inscribir(ciclo="ciclo uno")
        self.assertEqual(Inscripcion.objects.count(), 0)

    def test_nota_fuera_de_rango(self):
        self.inscribir(nota="11")
        self.inscribir(nota="-1")
        self.assertEqual(Inscripcion.objects.count(), 0)

    def test_estados_segun_nota(self):
        i = Inscripcion(nota=None)
        self.assertEqual(i.estado, "Pendiente")
        i.nota = Decimal("5.99"); self.assertEqual(i.estado, "Reprobada")
        i.nota = Decimal("6.00"); self.assertEqual(i.estado, "Aprobada")

    def test_poner_nota_y_promedio_en_expediente(self):
        a = Inscripcion.objects.create(estudiante=self.estudiante, materia=self.materia, ciclo="2026-I")
        r = self.client.post(reverse("inscripcion_editar", args=[a.pk]), {"ciclo": "2026-I", "nota": "8.00"})
        self.assertEqual(r.status_code, 302)
        a.refresh_from_db()
        self.assertEqual(a.nota, Decimal("8.00"))
        ctx = self.client.get(reverse("estudiante_detalle", args=[self.estudiante.pk])).context
        self.assertEqual(ctx["promedio"], Decimal("8.00"))
        self.assertEqual(ctx["aprobadas"], 1)

    def test_editar_no_cambia_la_materia(self):
        a = Inscripcion.objects.create(estudiante=self.estudiante, materia=self.materia, ciclo="2026-I")
        self.client.post(reverse("inscripcion_editar", args=[a.pk]),
                         {"materia": self.materia_otra.pk, "ciclo": "2026-I", "nota": "7"})
        a.refresh_from_db()
        self.assertEqual(a.materia, self.materia)

    def test_eliminar_inscripcion(self):
        a = Inscripcion.objects.create(estudiante=self.estudiante, materia=self.materia, ciclo="2026-I")
        self.client.post(reverse("inscripcion_eliminar", args=[a.pk]))
        self.assertEqual(Inscripcion.objects.count(), 0)


class ReportesTests(BaseTest):
    def setUp(self):
        super().setUp()
        Inscripcion.objects.create(estudiante=self.estudiante, materia=self.materia, ciclo="2026-I", nota=Decimal("9"))

    def test_reportes_responde_con_datos(self):
        r = self.client.get(reverse("reportes"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["total_aprobadas"], 1)
        self.assertEqual(r.context["promedio_general"], Decimal("9"))

    def test_csv_estudiantes(self):
        r = self.client.get(reverse("exportar_estudiantes_csv"))
        self.assertEqual(r["Content-Type"], "text/csv; charset=utf-8")
        texto = r.content.decode("utf-8-sig")
        self.assertIn("L002", texto)
        self.assertIn("9.00", texto)

    def test_csv_notas(self):
        texto = self.client.get(reverse("exportar_notas_csv")).content.decode("utf-8-sig")
        self.assertIn("Programación I", texto)
        self.assertIn("Aprobada", texto)


class DatosDemoTests(TestCase):
    def test_comando_es_idempotente(self):
        call_command("cargar_datos_demo", verbosity=0)
        call_command("cargar_datos_demo", verbosity=0)
        self.assertEqual(Estudiante.objects.count(), 12)
        self.assertEqual(Carrera.objects.count(), 3)
