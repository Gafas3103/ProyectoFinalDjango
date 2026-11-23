# Rutas con Historia

Proyecto de turismo cultural.

Integrantes: Cristian Serrano, Alejandro Rivera y Palencia Florez.

## Avance 1

Primer modulo: lugares culturales.

- Inicio de sesion con JWT.
- Crear, listar, consultar y editar lugares.
- Desactivar sin borrar de la base de datos.
- Buscar por nombre o municipio desde la pantalla.
- Mostrar tambien los inactivos.
- Validar nombre y municipio con expresiones regulares.
- Evitar el mismo nombre de lugar en el mismo municipio.

La interfaz usa HTML, JavaScript y Bootstrap 5.3.8 guardado en el proyecto.
El formulario envia peticiones a Django REST, que guarda los datos.

## Ejecutar en PowerShell

Desde la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py cargar_lugares_demo
.\.venv\Scripts\python.exe manage.py runserver 8001
```

Si el entorno y tu usuario ya existen, basta con migrate y runserver.
Abre http://127.0.0.1:8001/ e ingresa con el usuario de Django.
El puerto 8001 permite dejar otro proyecto en el puerto 8000.
Los datos de ejemplo son ficticios. El comando no duplica los ejemplos si lo repites.

## Archivos del modulo

- `turismo/models.py`: datos de los lugares.
- `turismo/repository`: consultas a la base de datos.
- `turismo/service`: reglas de negocio.
- `turismo/serializers`: validaciones y conversion a JSON.
- `turismo/api`: peticiones y respuestas.
- `turismo/templates`: pantalla HTML.
- `turismo/static`: estilos, Bootstrap y JavaScript.

## API

Todas las operaciones de lugares requieren `Authorization: Bearer TU_ACCESS`.

| Ruta | Metodos |
| --- | --- |
| `/api/token/` | POST para iniciar sesion |
| `/api/token/refresh/` | POST para renovar el token |
| `/api/lugares/` | GET y POST |
| `/api/lugares/1/` | GET, PUT, PATCH y DELETE |
| `/api/lugares/?incluir_inactivos=1` | GET con activos e inactivos |

El 1 es un ID de ejemplo. DELETE cambia `activo` a false.
Un lugar inactivo se puede consultar, pero no editar.
Postman: inicia sesion con la peticion 1 y usa las peticiones 20 a 25.
Para clonar la configuracion local de Postman, consulta `postman/LEEME.txt`.

## Pruebas

```powershell
.\.venv\Scripts\python.exe manage.py test
```

Se ejecutan 22 pruebas: 12 del modulo de turismo y 10 del ejercicio de clientes.
Tambien se comprobo manualmente el CRUD desde la interfaz.

## Base de datos

Por ahora se prueba localmente con SQLite. El proyecto final pide PostgreSQL.
`config/settings.py` tiene una opcion para PostgreSQL mediante `DB_ENGINE=postgresql`
y las variables `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.
La configuracion espera el esquema `api_rest`. La conexion a PostgreSQL sigue pendiente.

Quedan pendientes tradiciones, rutas, eventos, reservas y resenas, ademas de las
pruebas funcionales automatizadas, de rendimiento y SonarQube.
El ejercicio anterior de clientes permanece en `customers`.

Referencias: https://docs.djangoproject.com/en/5.2/howto/static-files/
y https://getbootstrap.com/docs/5.3/.
