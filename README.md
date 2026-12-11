# Rutas con Historia

Aplicación web de turismo cultural. API REST con Django REST Framework, autenticación JWT, PostgreSQL y pantallas en HTML, JavaScript y Bootstrap.

Equipo: Cristian Serrano, Alejandro Rivera y Palencia Florez.

## Módulos

Todos tienen borrado lógico (el registro se conserva con `activo = False`).

| Módulo | API | Pantalla |
| --- | --- | --- |
| Lugares culturales | `/api/lugares/` | `/` |
| Tradiciones locales | `/api/tradiciones/` | `/tradiciones/` |
| Rutas culturales | `/api/rutas/` | `/rutas/` |
| Eventos culturales | `/api/eventos/` | `/eventos/` |
| Reservas (control de cupos) | `/api/reservas/` | `/reservas/` |
| Reseñas | `/api/resenas/` | `/resenas/` |

Inicio de sesión: `POST /api/token/` (devuelve `access` y `refresh`) y `POST /api/token/refresh/`.
Las demás rutas piden el encabezado `Authorization: Bearer <access>`.
La carpeta `customers/` es una práctica anterior (clientes y tipos de documento) y no pertenece al turismo.

El código sigue las capas `api → serializer → service → repository → models` dentro de `turismo/`.

## Instalación (Windows, PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npm install
```

## Ejecutar

```powershell
.\scripts\iniciar.ps1
```

Activa `.venv`, pide la clave de PostgreSQL (oculta), aplica las migraciones y enciende el servidor en `http://127.0.0.1:8001/`.
Opciones: `-Base e2e` usa la base `db_turismo_e2e` (para Cypress) y `-Base sqlite` usa `db.sqlite3` sin contraseña.

Primera vez: crear las bases en PostgreSQL y un usuario, y cargar datos de ejemplo.

```powershell
python manage.py createsuperuser
python manage.py cargar_lugares_demo
python manage.py cargar_tradiciones_demo
python manage.py cargar_rutas_demo
python manage.py cargar_eventos_demo
python manage.py cargar_resenas_demo TU_USUARIO
```

Cada base necesita el esquema `api_rest` (`CREATE SCHEMA IF NOT EXISTS api_rest;`). Las bases y los usuarios no se suben a Git.

## Variables de entorno

- `DB_ENGINE=postgresql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`: sin ellas se usa SQLite.
- `DJANGO_SECRET_KEY` y `DJANGO_DEBUG` (`1` por defecto).
- `CYPRESS_USUARIO` y `CYPRESS_CLAVE`: usuario de pruebas para Cypress y Newman.

No se escriben contraseñas en el repositorio.

## Pruebas

| Tipo | Comando |
| --- | --- |
| Django (unitarias aisladas y de API) y JavaScript | `.\scripts\pruebas.ps1` |
| Funcionales con Cypress | `npx cypress run` |
| API con Newman (colección con validaciones) | `.\scripts\newman.ps1` |

Cypress y Newman necesitan la aplicación encendida con la base `e2e` y el usuario de pruebas.
Pendientes: rendimiento (k6) y análisis con SonarQube.

## Documentación

`docs/GUIA_PROYECTO.md` (paso a paso y explicación del código), `docs/GUION_DEMO.md`, `docs/AVANCE_*.md` (reglas de cada módulo) y `docs/REVISION_BUGS.md` (problemas encontrados y cómo se resolvieron).
