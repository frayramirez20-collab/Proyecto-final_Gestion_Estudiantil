from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from estudiantes import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth_views.LoginView.as_view(template_name="estudiantes/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("", views.inicio, name="inicio"),
    path("estudiantes/nuevo/", views.estudiante_crear, name="estudiante_crear"),
    path("estudiantes/<int:pk>/", views.estudiante_detalle, name="estudiante_detalle"),
    path("estudiantes/<int:pk>/editar/", views.estudiante_editar, name="estudiante_editar"),
    path("estudiantes/<int:pk>/eliminar/", views.estudiante_eliminar, name="estudiante_eliminar"),
    path("estudiantes/<int:estudiante_pk>/inscribir/", views.inscripcion_crear, name="inscripcion_crear"),

    path("carreras/", views.carreras_lista, name="carreras_lista"),
    path("carreras/nueva/", views.carrera_crear, name="carrera_crear"),
    path("carreras/<int:pk>/editar/", views.carrera_editar, name="carrera_editar"),
    path("carreras/<int:pk>/eliminar/", views.carrera_eliminar, name="carrera_eliminar"),

    path("materias/", views.materias_lista, name="materias_lista"),
    path("materias/nueva/", views.materia_crear, name="materia_crear"),
    path("materias/<int:pk>/editar/", views.materia_editar, name="materia_editar"),
    path("materias/<int:pk>/eliminar/", views.materia_eliminar, name="materia_eliminar"),

    path("inscripciones/<int:pk>/editar/", views.inscripcion_editar, name="inscripcion_editar"),
    path("inscripciones/<int:pk>/eliminar/", views.inscripcion_eliminar, name="inscripcion_eliminar"),

    path("reportes/", views.reportes, name="reportes"),
    path("reportes/estudiantes.csv", views.exportar_estudiantes_csv, name="exportar_estudiantes_csv"),
    path("reportes/notas.csv", views.exportar_notas_csv, name="exportar_notas_csv"),
]
