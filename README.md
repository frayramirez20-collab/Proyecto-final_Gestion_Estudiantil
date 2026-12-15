<p align="center"><img src="assets/logo.png" alt="Logo del Sistema de Gestión Estudiantil" width="150"></p>

# Sistema de Gestión Estudiantil

Aplicación web académica para administrar estudiantes, carreras, materias, inscripciones y notas, con reportes y exportación a CSV.

## Integrantes
| Nombre | Carnet |
|---|---|
| Fray Stid Ramirez Ordoñez | SMSS021824 |

## Descripción
Resuelve el problema de llevar el control académico de los estudiantes de forma dispersa en papel u hojas de cálculo: permite registrar estudiantes con su carnet único, asignarles materias de su carrera por ciclo, registrar sus notas y consultar su promedio y estado (aprobada, reprobada o pendiente).

## Funcionalidades
- **Inicio de sesión**: todas las pantallas requieren usuario y contraseña.
- **Estudiantes**: registrar, editar, eliminar, buscar (nombre, apellido, correo o carnet), filtrar por carrera y paginación.
- **Carnet único** por estudiante.
- **Carreras** y **materias** (código, nombre, unidades valorativas), con protección contra borrados que dejarían datos huérfanos.
- **Inscripciones y notas**: inscribir al estudiante en materias de su carrera por ciclo (`2026-I`, `2026-II`) y registrar la nota (0 a 10; aprueba con 6.00 o más).
- **Expediente académico** por estudiante: promedio, aprobadas, reprobadas y pendientes.
- **Reportes**: promedio general, resumen por carrera, rendimiento por materia y top 5 de promedios.
- **Exportar a CSV** (estudiantes y notas), compatible con Excel.
- **Panel de administración** de Django en `/admin/` (solo usuarios staff).

## Librerías y versiones
| Componente | Versión |
|---|---|
| Python | 3.12 o superior (probado en 3.12 y 3.13) |
| Django | 5.2.8 |
| SQLite | 3 (incluido con Python) |

Las dependencias están en `requirements.txt`.

## Instalación

**Windows (CMD o PowerShell)**
```bash
git clone https://github.com/USUARIO/REPOSITORIO.git
cd REPOSITORIO
python -m venv entorno
entorno\Scripts\activate
pip install -r requirements.txt
python manage.py runserver
```

**Linux / macOS**
```bash
git clone https://github.com/USUARIO/REPOSITORIO.git
cd REPOSITORIO
python3 -m venv entorno
source entorno/bin/activate
pip install -r requirements.txt
python manage.py runserver
```

Luego abre <http://127.0.0.1:8000/>.

El repositorio ya incluye `db.sqlite3` con **datos de demostración** y este usuario:

| Usuario | Contraseña |
|---|---|
| `admin` | `admin12345` |

> Estas credenciales son solo para pruebas académicas.

### ¿Quieres empezar con la base de datos vacía?
```bash
# borra db.sqlite3 y luego:
python manage.py migrate
python manage.py createsuperuser
```
Para volver a cargar los datos de ejemplo: `python manage.py cargar_datos_demo`

## Pruebas automáticas
```bash
python manage.py test
```
Ejecuta 32 pruebas (acceso con login, CRUD, validaciones, inscripciones, notas, reportes y CSV).

## Documentación
- [`docs/Laboratorio1_GestionEstudiantil.pdf`](docs/Laboratorio1_GestionEstudiantil.pdf): problema, objetivos, delimitación, tecnologías y requerimientos.
- [`docs/Laboratorio2_Documentacion_GestionEstudiantil.pdf`](docs/Laboratorio2_Documentacion_GestionEstudiantil.pdf): funcionalidades implementadas y anexos con capturas de pantalla.

## Estructura del proyecto
```
gestion-estudiantil/
├── manage.py
├── requirements.txt
├── db.sqlite3                 # base de datos con datos de demo
├── assets/logo.png            # logo del proyecto
├── docs/                      # documentos PDF de las entregas
├── config/                    # configuración (settings, urls)
├── estudiantes/               # aplicación principal
│   ├── models.py              # Carrera, Estudiante, Carnet, Materia, Inscripcion
│   ├── forms.py               # formularios y validaciones
│   ├── views.py               # lógica de cada pantalla
│   ├── tests.py               # pruebas automáticas
│   └── management/commands/   # cargar_datos_demo
├── templates/estudiantes/     # plantillas HTML
└── static/estudiantes/        # estilos CSS
```
