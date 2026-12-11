# Proyecto Final Django - API de clientes

API REST hecha con Django y Django REST Framework. Maneja **tipos de documento** y **clientes**, con autenticación JWT.

## Requisitos

- Python 3.13
- Dependencias de `requirements.txt`

## Instalación

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
```

## Ejecutar

```powershell
python manage.py runserver 8001
```

Panel de administración: http://localhost:8001/admin/

## Autenticación

Todas las rutas (excepto el token) piden el header `Authorization: Bearer <access>`.

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/token/` | Obtiene `access` y `refresh` con `username` y `password` |
| POST | `/api/token/refresh/` | Renueva el `access` con el `refresh` |

## Tipos de documento

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/typedocuments/` | Lista los tipos |
| POST | `/typedocuments/` | Crea un tipo (`type_name`) |
| GET | `/typedocuments/<id>/` | Consulta un tipo |
| PUT / PATCH | `/typedocuments/<id>/` | Actualiza un tipo |
| DELETE | `/typedocuments/<id>/` | Elimina el tipo (no se puede si tiene clientes) |

## Clientes

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/customers/` | Lista los clientes |
| POST | `/customers/` | Crea un cliente |
| GET | `/customers/<id>/` | Consulta un cliente |
| PUT / PATCH | `/customers/<id>/` | Actualiza un cliente activo |
| DELETE | `/customers/<id>/` | Desactiva el cliente (no lo borra) |
| GET | `/customers/search/?email=...` | Busca por correo |
| GET | `/customers/search/?document=...` | Busca por documento |

## Pruebas

```powershell
python manage.py test customers
```

## Variables de entorno (opcionales)

Se lee automaticamente el archivo `.env` de esta carpeta. Las variables definidas
en la terminal tienen prioridad. Usa `.env.example` como plantilla y coloca tu clave
solo en `.env`, que no se sube a GitHub.

La configuracion y la prueba local de PostgreSQL estan en
[docs/PRUEBA_POSTGRESQL.md](docs/PRUEBA_POSTGRESQL.md).

- `DJANGO_SECRET_KEY`: clave secreta. Tiene un valor local por defecto.
- `DJANGO_DEBUG`: `1` (por defecto) o `0`.
- `DB_ENGINE=postgresql` junto con `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`. Si no se define, usa SQLite (`db.sqlite3`).

## Colección de Postman

La carpeta `postman/` explica cómo configurar las variables `username` y `password` de la colección local. Las credenciales no se suben al repositorio.
