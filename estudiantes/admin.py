from django.contrib import admin

from .models import Carnet, Carrera, Estudiante, Inscripcion, Materia


@admin.register(Carrera)
class CarreraAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


class CarnetInline(admin.StackedInline):
    model = Carnet
    extra = 0


@admin.register(Estudiante)
class EstudianteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "apellido", "correo", "carrera")
    search_fields = ("nombre", "apellido", "correo", "carnet__codigo")
    list_filter = ("carrera",)
    inlines = [CarnetInline]


@admin.register(Carnet)
class CarnetAdmin(admin.ModelAdmin):
    list_display = ("codigo", "estudiante", "fecha_emision")
    search_fields = ("codigo", "estudiante__nombre", "estudiante__apellido")


@admin.register(Materia)
class MateriaAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "carrera", "unidades_valorativas")
    list_filter = ("carrera",)
    search_fields = ("codigo", "nombre")


@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    list_display = ("estudiante", "materia", "ciclo", "nota")
    list_filter = ("ciclo", "materia__carrera")
    search_fields = ("estudiante__nombre", "estudiante__apellido", "materia__codigo")
