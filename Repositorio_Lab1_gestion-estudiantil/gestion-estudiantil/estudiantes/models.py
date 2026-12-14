from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models


class Carrera(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "Carrera"
        verbose_name_plural = "Carreras"

    def __str__(self):
        return self.nombre


class Estudiante(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)
    carrera = models.ForeignKey(Carrera, on_delete=models.PROTECT, related_name="estudiantes")
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["apellido", "nombre"]
        verbose_name = "Estudiante"
        verbose_name_plural = "Estudiantes"

    def __str__(self):
        return f"{self.nombre} {self.apellido}"


class Carnet(models.Model):
    estudiante = models.OneToOneField(Estudiante, on_delete=models.CASCADE, related_name="carnet")
    codigo = models.CharField(max_length=30, unique=True)
    fecha_emision = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["codigo"]
        verbose_name = "Carnet"
        verbose_name_plural = "Carnets"

    def __str__(self):
        return self.codigo


class Materia(models.Model):
    codigo = models.CharField(max_length=15, unique=True)
    nombre = models.CharField(max_length=120)
    carrera = models.ForeignKey(Carrera, on_delete=models.PROTECT, related_name="materias")
    unidades_valorativas = models.PositiveSmallIntegerField(
        default=4,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        verbose_name="Unidades valorativas",
    )

    class Meta:
        ordering = ["codigo"]
        verbose_name = "Materia"
        verbose_name_plural = "Materias"

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Inscripcion(models.Model):
    """Inscripción de un estudiante en una materia durante un ciclo, con su nota (0 a 10)."""

    NOTA_APROBACION = Decimal("6.00")

    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE, related_name="inscripciones")
    materia = models.ForeignKey(Materia, on_delete=models.PROTECT, related_name="inscripciones")
    ciclo = models.CharField(
        max_length=10,
        validators=[RegexValidator(r"^\d{4}-(I|II)$", "Use el formato 2026-I o 2026-II.")],
        help_text="Formato: 2026-I o 2026-II",
    )
    nota = models.DecimalField(
        max_digits=4, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("10"))],
        help_text="Entre 0 y 10. Déjala vacía si aún no hay nota.",
    )
    fecha_inscripcion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-ciclo", "materia__codigo"]
        verbose_name = "Inscripción"
        verbose_name_plural = "Inscripciones"
        constraints = [
            models.UniqueConstraint(fields=["estudiante", "materia", "ciclo"], name="inscripcion_unica_por_ciclo"),
        ]

    def __str__(self):
        return f"{self.estudiante} · {self.materia.codigo} · {self.ciclo}"

    @property
    def estado(self):
        if self.nota is None:
            return "Pendiente"
        return "Aprobada" if self.nota >= self.NOTA_APROBACION else "Reprobada"
