"""Carga datos de ejemplo para probar el sistema: python manage.py cargar_datos_demo"""
import random
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from estudiantes.models import Carnet, Carrera, Estudiante, Inscripcion, Materia

PLAN = {
    "Ingeniería en Sistemas": [
        ("PRG101", "Programación I"), ("PRG201", "Programación II"),
        ("BDD101", "Bases de Datos"), ("MAT101", "Matemática I"),
    ],
    "Licenciatura en Administración de Empresas": [
        ("ADM101", "Fundamentos de Administración"), ("CON101", "Contabilidad I"),
        ("MKT101", "Mercadeo"), ("ECO101", "Economía"),
    ],
    "Licenciatura en Ciencias Jurídicas": [
        ("DER101", "Introducción al Derecho"), ("DER201", "Derecho Civil"),
        ("DER301", "Derecho Penal"), ("LOG101", "Lógica Jurídica"),
    ],
}

NOMBRES = ["Ana", "Luis", "María", "Carlos", "Sofía", "Diego", "Valeria", "Jorge", "Camila", "Andrés", "Lucía", "Mateo"]
APELLIDOS = ["Hernández", "Martínez", "López", "García", "Rivera", "Flores", "Castillo", "Ramos", "Mejía", "Portillo", "Ortiz", "Cruz"]


class Command(BaseCommand):
    help = "Crea carreras, materias, estudiantes de ejemplo y un usuario administrador (admin / admin12345)."

    def handle(self, *args, **opciones):
        azar = random.Random(2026)  # semilla fija: siempre los mismos datos
        materias_por_carrera = {}
        for nombre_carrera, materias in PLAN.items():
            carrera, _ = Carrera.objects.get_or_create(nombre=nombre_carrera)
            materias_por_carrera[carrera] = [
                Materia.objects.get_or_create(
                    codigo=codigo, defaults={"nombre": nombre, "carrera": carrera, "unidades_valorativas": 4}
                )[0]
                for codigo, nombre in materias
            ]

        carreras = list(materias_por_carrera)
        for n in range(12):
            correo = f"estudiante{n + 1:02d}@ejemplo.com"
            if Estudiante.objects.filter(correo=correo).exists():
                continue
            carrera = carreras[n % len(carreras)]
            estudiante = Estudiante.objects.create(
                nombre=NOMBRES[n], apellido=APELLIDOS[n], correo=correo, carrera=carrera
            )
            Carnet.objects.create(estudiante=estudiante, codigo=f"DEMO-{n + 1:03d}")
            for materia in materias_por_carrera[carrera][: azar.randint(2, 4)]:
                nota = Decimal(str(round(azar.uniform(3.5, 10), 2))) if azar.random() > 0.2 else None
                Inscripcion.objects.create(estudiante=estudiante, materia=materia, ciclo="2026-I", nota=nota)

        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@ejemplo.com", "admin12345")
        self.stdout.write(self.style.SUCCESS("Datos de demo listos. Usuario: admin · Contraseña: admin12345"))
