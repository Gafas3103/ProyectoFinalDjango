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

Activa `.venv`, lee tu conexion de `.env`, aplica las migraciones y enciende
el servidor en `http://127.0.0.1:8001/`. Solo pide la clave si no esta configurada.
En el equipo de Cristian usa `turismo_cultural`, usuario `turismo_app` y puerto
`5433`; inicia su PostgreSQL local si hace falta.

Opciones: `-Base e2e` usa `db_turismo_e2e` (o `DB_E2E_NAME`) y
`-Base sqlite` fuerza SQLite aunque exista un `.env` con PostgreSQL.
Para las pruebas de navegador y Newman, usa otra terminal y otro puerto:

```powershell
.\scripts\iniciar.ps1 -Base e2e -Puerto 8002
```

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
- `DB_E2E_NAME`: base separada para Cypress y Newman, por defecto `db_turismo_e2e`.
- `DJANGO_SECRET_KEY` y `DJANGO_DEBUG` (`1` por defecto).
- `CYPRESS_USUARIO` y `CYPRESS_CLAVE`: usuario de pruebas para Cypress y Newman.

No se escriben contraseñas en el repositorio.

Se lee automaticamente `.env` en esta carpeta. Las variables definidas en la
terminal tienen prioridad. Usa `.env.example` como plantilla; la clave real solo
va en `.env`, que no se sube a GitHub. No se cambian el usuario ni el puerto
configurados al elegir la base de pruebas.

## Pruebas

| Tipo | Comando |
| --- | --- |
| Django (unitarias aisladas y de API) y JavaScript | `.\scripts\pruebas.ps1` |
| Funcionales con Cypress, servidor e2e en 8002 | `npx cypress run --browser edge --config baseUrl=http://127.0.0.1:8002` |
| API con Newman, servidor e2e en 8002 | `.\scripts\newman.ps1 -Url http://127.0.0.1:8002` |
| Rendimiento con k6, servidor e2e en 8002 | `.\scripts\rendimiento.ps1 -Perfil carga` |

Cypress y Newman necesitan la aplicación encendida con la base `e2e` y el usuario de pruebas.
Antes de la carga se puede comprobar la conexion con
`.\scripts\rendimiento.ps1 -Perfil humo`. Plan y resultados en
[docs/PRUEBAS_RENDIMIENTO.md](docs/PRUEBAS_RENDIMIENTO.md).
Cobertura Python: `.\scripts\cobertura.ps1 -Base postgres`.
Resultados actuales de cobertura y SonarQube en
[docs/SONAR_COBERTURA.md](docs/SONAR_COBERTURA.md). El servidor local se abre en
`http://127.0.0.1:9000` mientras esté iniciado.

## Documentación

- [Guia desde cero: CRUD, archivos, pruebas y presentacion](docs/GUIA_DESDE_CERO.md).
- [Contexto para que el equipo termine el proyecto](docs/CONTEXTO_PARA_TERMINAR.md).
- [Cobertura y estado de SonarQube](docs/SONAR_COBERTURA.md).

Configuracion y prueba local de PostgreSQL:
[docs/PRUEBA_POSTGRESQL.md](docs/PRUEBA_POSTGRESQL.md).

`docs/GUIA_PROYECTO.md` (paso a paso y explicación del código), `docs/GUION_DEMO.md`, `docs/AVANCE_*.md` (reglas de cada módulo) y `docs/REVISION_BUGS.md` (problemas encontrados y cómo se resolvieron).
