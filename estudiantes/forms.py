from django import forms
from django.db import transaction

from .models import Carnet, Carrera, Estudiante, Inscripcion, Materia


class EstudianteForm(forms.ModelForm):
    codigo_carnet = forms.CharField(max_length=30, label="Código de carnet")

    class Meta:
        model = Estudiante
        fields = ["nombre", "apellido", "correo", "carrera"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre"}),
            "apellido": forms.TextInput(attrs={"placeholder": "Apellido"}),
            "correo": forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com"}),
        }

    def __init__(self, *args, **kwargs):
        self.instance_original = kwargs.get("instance")
        super().__init__(*args, **kwargs)
        if self.instance_original and hasattr(self.instance_original, "carnet"):
            self.fields["codigo_carnet"].initial = self.instance_original.carnet.codigo

    def clean_codigo_carnet(self):
        codigo = self.cleaned_data["codigo_carnet"].strip()
        qs = Carnet.objects.filter(codigo__iexact=codigo)
        if self.instance_original:
            qs = qs.exclude(estudiante=self.instance_original)
        if qs.exists():
            raise forms.ValidationError("Ese código de carnet ya está registrado.")
        return codigo

    @transaction.atomic
    def save(self, commit=True):
        estudiante = super().save(commit=commit)
        if commit:
            Carnet.objects.update_or_create(
                estudiante=estudiante,
                defaults={"codigo": self.cleaned_data["codigo_carnet"]},
            )
        return estudiante


class CarreraForm(forms.ModelForm):
    class Meta:
        model = Carrera
        fields = ["nombre", "descripcion"]
        widgets = {"descripcion": forms.Textarea(attrs={"rows": 3})}


class MateriaForm(forms.ModelForm):
    class Meta:
        model = Materia
        fields = ["codigo", "nombre", "carrera", "unidades_valorativas"]
        widgets = {"codigo": forms.TextInput(attrs={"placeholder": "Ej: PRG101"})}

    def clean_codigo(self):
        return self.cleaned_data["codigo"].strip().upper()


class InscripcionForm(forms.ModelForm):
    """Inscribe a un estudiante en una materia de SU carrera. Al editar, la materia no se puede cambiar."""

    class Meta:
        model = Inscripcion
        fields = ["materia", "ciclo", "nota"]
        widgets = {
            "ciclo": forms.TextInput(attrs={"placeholder": "2026-II"}),
            "nota": forms.NumberInput(attrs={"step": "0.01", "min": "0", "max": "10"}),
        }

    def __init__(self, *args, estudiante, **kwargs):
        super().__init__(*args, **kwargs)
        self.estudiante = estudiante
        self.fields["materia"].queryset = Materia.objects.filter(carrera=estudiante.carrera)
        if self.instance.pk:
            self.fields["materia"].disabled = True

    def clean_ciclo(self):
        return self.cleaned_data["ciclo"].strip().upper()

    def clean(self):
        datos = super().clean()
        materia, ciclo = datos.get("materia"), datos.get("ciclo")
        if materia and ciclo:
            repetida = Inscripcion.objects.filter(
                estudiante=self.estudiante, materia=materia, ciclo=ciclo
            ).exclude(pk=self.instance.pk)
            if repetida.exists():
                raise forms.ValidationError("El estudiante ya está inscrito en esa materia en ese ciclo.")
        return datos

    def save(self, commit=True):
        self.instance.estudiante = self.estudiante
        return super().save(commit=commit)
