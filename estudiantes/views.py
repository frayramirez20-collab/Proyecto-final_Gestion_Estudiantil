import csv

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import CarreraForm, EstudianteForm, InscripcionForm, MateriaForm
from .models import Carnet, Carrera, Estudiante, Inscripcion, Materia

POR_PAGINA = 10


def _formulario(request, form, titulo, volver_url):
    return render(request, "estudiantes/formulario.html",
                  {"form": form, "titulo": titulo, "volver_url": volver_url})


def _confirmar(request, objeto, tipo, volver_url):
    return render(request, "estudiantes/confirmar_eliminacion.html",
                  {"objeto": objeto, "tipo": tipo, "volver_url": volver_url})


# ---------------------------------------------------------------- Estudiantes
@login_required
def inicio(request):
    q = request.GET.get("q", "").strip()
    carrera_id = request.GET.get("carrera", "")
    estudiantes = Estudiante.objects.select_related("carrera", "carnet")
    if q:
        estudiantes = estudiantes.filter(
            Q(nombre__icontains=q) | Q(apellido__icontains=q) |
            Q(correo__icontains=q) | Q(carnet__codigo__icontains=q)
        ).distinct()
    if carrera_id:
        estudiantes = estudiantes.filter(carrera_id=carrera_id)

    pagina = Paginator(estudiantes, POR_PAGINA).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)

    contexto = {
        "pagina": pagina,
        "estudiantes": pagina,
        "carreras": Carrera.objects.all(),
        "q": q,
        "carrera_seleccionada": carrera_id,
        "query_string": params.urlencode(),
        "total_estudiantes": Estudiante.objects.count(),
        "total_carreras": Carrera.objects.count(),
        "total_carnets": Carnet.objects.count(),
        "total_materias": Materia.objects.count(),
        "total_inscripciones": Inscripcion.objects.count(),
    }
    return render(request, "estudiantes/inicio.html", contexto)


@login_required
def estudiante_detalle(request, pk):
    estudiante = get_object_or_404(Estudiante.objects.select_related("carrera"), pk=pk)
    inscripciones = estudiante.inscripciones.select_related("materia")
    notas = inscripciones.filter(nota__isnull=False)
    contexto = {
        "estudiante": estudiante,
        "inscripciones": inscripciones,
        "promedio": notas.aggregate(p=Avg("nota"))["p"],
        "aprobadas": notas.filter(nota__gte=Inscripcion.NOTA_APROBACION).count(),
        "reprobadas": notas.filter(nota__lt=Inscripcion.NOTA_APROBACION).count(),
        "pendientes": inscripciones.filter(nota__isnull=True).count(),
    }
    return render(request, "estudiantes/estudiante_detalle.html", contexto)


@login_required
def estudiante_crear(request):
    form = EstudianteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "El estudiante se registró correctamente.")
        return redirect("inicio")
    return _formulario(request, form, "Registrar estudiante", reverse("inicio"))


@login_required
def estudiante_editar(request, pk):
    estudiante = get_object_or_404(Estudiante, pk=pk)
    form = EstudianteForm(request.POST or None, instance=estudiante)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Los datos del estudiante se actualizaron.")
        return redirect("inicio")
    return _formulario(request, form, "Editar estudiante", reverse("inicio"))


@login_required
def estudiante_eliminar(request, pk):
    estudiante = get_object_or_404(Estudiante, pk=pk)
    if request.method == "POST":
        estudiante.delete()
        messages.success(request, "El estudiante se eliminó correctamente.")
        return redirect("inicio")
    return _confirmar(request, estudiante, "estudiante", reverse("inicio"))


# ------------------------------------------------------------------- Carreras
@login_required
def carreras_lista(request):
    carreras = Carrera.objects.annotate(
        total_estudiantes=Count("estudiantes", distinct=True),
        total_materias=Count("materias", distinct=True),
    )
    return render(request, "estudiantes/carreras.html", {"carreras": carreras})


@login_required
def carrera_crear(request):
    form = CarreraForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "La carrera se creó correctamente.")
        return redirect("carreras_lista")
    return _formulario(request, form, "Nueva carrera", reverse("carreras_lista"))


@login_required
def carrera_editar(request, pk):
    carrera = get_object_or_404(Carrera, pk=pk)
    form = CarreraForm(request.POST or None, instance=carrera)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "La carrera se actualizó correctamente.")
        return redirect("carreras_lista")
    return _formulario(request, form, "Editar carrera", reverse("carreras_lista"))


@login_required
def carrera_eliminar(request, pk):
    carrera = get_object_or_404(Carrera, pk=pk)
    if request.method == "POST":
        if carrera.estudiantes.exists() or carrera.materias.exists():
            messages.error(request, "No se puede eliminar una carrera que tiene estudiantes o materias asociadas.")
            return redirect("carreras_lista")
        carrera.delete()
        messages.success(request, "La carrera se eliminó correctamente.")
        return redirect("carreras_lista")
    return _confirmar(request, carrera, "carrera", reverse("carreras_lista"))


# -------------------------------------------------------------------- Materias
@login_required
def materias_lista(request):
    carrera_id = request.GET.get("carrera", "")
    materias = Materia.objects.select_related("carrera").annotate(total_inscritos=Count("inscripciones"))
    if carrera_id:
        materias = materias.filter(carrera_id=carrera_id)
    return render(request, "estudiantes/materias.html", {
        "materias": materias,
        "carreras": Carrera.objects.all(),
        "carrera_seleccionada": carrera_id,
    })


@login_required
def materia_crear(request):
    form = MateriaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "La materia se creó correctamente.")
        return redirect("materias_lista")
    return _formulario(request, form, "Nueva materia", reverse("materias_lista"))


@login_required
def materia_editar(request, pk):
    materia = get_object_or_404(Materia, pk=pk)
    form = MateriaForm(request.POST or None, instance=materia)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "La materia se actualizó correctamente.")
        return redirect("materias_lista")
    return _formulario(request, form, "Editar materia", reverse("materias_lista"))


@login_required
def materia_eliminar(request, pk):
    materia = get_object_or_404(Materia, pk=pk)
    if request.method == "POST":
        if materia.inscripciones.exists():
            messages.error(request, "No se puede eliminar una materia que tiene inscripciones.")
            return redirect("materias_lista")
        materia.delete()
        messages.success(request, "La materia se eliminó correctamente.")
        return redirect("materias_lista")
    return _confirmar(request, materia, "materia", reverse("materias_lista"))


# --------------------------------------------------------------- Inscripciones
@login_required
def inscripcion_crear(request, estudiante_pk):
    estudiante = get_object_or_404(Estudiante, pk=estudiante_pk)
    form = InscripcionForm(request.POST or None, estudiante=estudiante)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "La inscripción se registró correctamente.")
        return redirect("estudiante_detalle", pk=estudiante.pk)
    return _formulario(request, form, f"Inscribir materia · {estudiante}",
                       reverse("estudiante_detalle", args=[estudiante.pk]))


@login_required
def inscripcion_editar(request, pk):
    inscripcion = get_object_or_404(Inscripcion.objects.select_related("estudiante"), pk=pk)
    form = InscripcionForm(request.POST or None, instance=inscripcion, estudiante=inscripcion.estudiante)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "La inscripción se actualizó correctamente.")
        return redirect("estudiante_detalle", pk=inscripcion.estudiante_id)
    return _formulario(request, form, f"Editar inscripción · {inscripcion.estudiante}",
                       reverse("estudiante_detalle", args=[inscripcion.estudiante_id]))


@login_required
def inscripcion_eliminar(request, pk):
    inscripcion = get_object_or_404(Inscripcion.objects.select_related("estudiante", "materia"), pk=pk)
    volver = reverse("estudiante_detalle", args=[inscripcion.estudiante_id])
    if request.method == "POST":
        inscripcion.delete()
        messages.success(request, "La inscripción se eliminó correctamente.")
        return redirect(volver)
    return _confirmar(request, inscripcion, "inscripción", volver)


# -------------------------------------------------------------------- Reportes
@login_required
def reportes(request):
    con_nota = Inscripcion.objects.filter(nota__isnull=False)
    contexto = {
        "por_carrera": Carrera.objects.annotate(
            total_estudiantes=Count("estudiantes", distinct=True),
            promedio=Avg("estudiantes__inscripciones__nota"),
        ),
        "por_materia": Materia.objects.select_related("carrera").annotate(
            inscritos=Count("inscripciones", distinct=True),
            aprobados=Count("inscripciones", filter=Q(inscripciones__nota__gte=Inscripcion.NOTA_APROBACION), distinct=True),
            promedio=Avg("inscripciones__nota"),
        ).filter(inscritos__gt=0),
        "mejores": Estudiante.objects.select_related("carrera").annotate(
            promedio=Avg("inscripciones__nota")
        ).filter(promedio__isnull=False).order_by("-promedio")[:5],
        "total_aprobadas": con_nota.filter(nota__gte=Inscripcion.NOTA_APROBACION).count(),
        "total_reprobadas": con_nota.filter(nota__lt=Inscripcion.NOTA_APROBACION).count(),
        "total_pendientes": Inscripcion.objects.filter(nota__isnull=True).count(),
        "promedio_general": con_nota.aggregate(p=Avg("nota"))["p"],
    }
    return render(request, "estudiantes/reportes.html", contexto)


def _respuesta_csv(nombre):
    respuesta = HttpResponse(content_type="text/csv; charset=utf-8")
    respuesta["Content-Disposition"] = f'attachment; filename="{nombre}"'
    respuesta.write("\ufeff")  # BOM: Excel abre bien los acentos
    return respuesta


@login_required
def exportar_estudiantes_csv(request):
    respuesta = _respuesta_csv("estudiantes.csv")
    escritor = csv.writer(respuesta)
    escritor.writerow(["Carnet", "Nombre", "Apellido", "Correo", "Carrera", "Promedio"])
    estudiantes = Estudiante.objects.select_related("carrera", "carnet").annotate(promedio=Avg("inscripciones__nota"))
    for e in estudiantes:
        carnet = e.carnet.codigo if hasattr(e, "carnet") else ""
        promedio = f"{e.promedio:.2f}" if e.promedio is not None else ""
        escritor.writerow([carnet, e.nombre, e.apellido, e.correo, e.carrera.nombre, promedio])
    return respuesta


@login_required
def exportar_notas_csv(request):
    respuesta = _respuesta_csv("notas.csv")
    escritor = csv.writer(respuesta)
    escritor.writerow(["Carnet", "Estudiante", "Materia", "Ciclo", "Nota", "Estado"])
    inscripciones = Inscripcion.objects.select_related("estudiante__carnet", "materia")
    for i in inscripciones:
        carnet = i.estudiante.carnet.codigo if hasattr(i.estudiante, "carnet") else ""
        escritor.writerow([carnet, str(i.estudiante), i.materia.nombre, i.ciclo,
                           "" if i.nota is None else i.nota, i.estado])
    return respuesta
