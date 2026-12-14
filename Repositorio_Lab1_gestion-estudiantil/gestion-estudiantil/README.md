# Sistema de Gestión Estudiantil

## Integrantes
| Nombre | Carnet |
|---|---|
| Fray Stid Ramirez Ordoñez | SMSS021824 |

## Descripción
Aplicación web académica que centraliza la información de estudiantes, carnés, carreras, materias y notas. Resuelve el problema de llevar estos datos de forma dispersa en papel u hojas de cálculo, evitando registros duplicados y facilitando la consulta del rendimiento académico.

## Documentación del Laboratorio 1
El documento PDF con la introducción, objetivos, delimitación, justificación de tecnologías y requerimientos está en [`docs/Laboratorio1_GestionEstudiantil.pdf`](docs/Laboratorio1_GestionEstudiantil.pdf).

## Cómo ejecutar el prototipo
Requiere Python 3.12 o superior. Desde la carpeta del proyecto, ejecutar uno por uno:
```bash
python -m venv entorno
entorno\Scripts\activate
pip install -r requirements.txt
python manage.py runserver
```
Luego abrir <http://127.0.0.1:8000/> e iniciar sesión con el usuario de prueba `admin` / `admin12345`.
