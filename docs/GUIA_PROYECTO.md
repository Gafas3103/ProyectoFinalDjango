# Guía completa del proyecto Rutas con Historia

Guía para entender, instalar, ejecutar, probar y explicar el proyecto, paso a paso.
Está escrita para alguien que empieza: cada comando va con su explicación y cada archivo con su propósito.

> **Importante: esta guía describe el estado de la rama `main` (commit `fb03f43`, 6 de diciembre de 2026).**
> `main` ya incluye rutas, eventos y reservas (Alejandro Rivera). La rama `cristian-serrano`, de donde nació `palencia-florez`,
> todavía no los tiene. Para tener todo en tu copia, ejecuta antes de empezar:
>
> ```powershell
> git fetch origin
> git merge origin/main
> ```
>
> Si Git avisa de conflictos, resuélvelos conservando los cambios de todos; no uses `force push`.

Contenido:

1. De qué trata el proyecto
2. Glosario de definiciones importantes
3. Instalación y ejecución paso a paso (Windows, PowerShell)
4. Comandos de pruebas
5. Cómo pasar a PostgreSQL
6. Git y GitHub paso a paso
7. Mapa de archivos
8. Explicación del código, archivo por archivo y línea por línea
9. Cómo agregar un módulo nuevo
10. Estado del proyecto y lo que falta

---

## 1. De qué trata el proyecto

**Rutas con Historia** es una aplicación web de turismo cultural. Permite registrar y consultar los lugares, tradiciones,
rutas, eventos, reservas y reseñas de una comunidad.

Lo que ya existe en `main`:

- Inicio de sesión con token JWT.
- Módulo **Lugares culturales**: crear, consultar, editar y desactivar, con validaciones.
- Módulo **Tradiciones locales**: lo mismo, con un tipo y un lugar opcional.
- Módulo **Rutas culturales**: recorridos que agrupan varios lugares en orden.
- Módulo **Eventos culturales**: actividades con fecha, cupos y precio, ligadas a un lugar.
- Módulo **Reservas**: cada usuario reserva cupos de un evento, con control de capacidad.
- Pantallas HTML con JavaScript y Bootstrap.
- Pruebas automáticas del backend y de JavaScript.

Lo que se evalúa en la materia Pruebas de Software no es solo que funcione, sino que esté **probado**: casos de prueba,
pruebas unitarias, pruebas de API, rendimiento, análisis de calidad y documentación de los resultados.

Los registros que dicen "ejemplo" son datos ficticios para mostrar el avance.

---

## 2. Glosario de definiciones importantes

| Término | Qué significa |
| --- | --- |
| **Django** | Framework de Python para crear aplicaciones web. Trae modelos, administrador, rutas y plantillas |
| **Django REST Framework (DRF)** | Extensión de Django para construir APIs REST |
| **API** | Conjunto de direcciones y métodos con los que un programa (o una pantalla) pide o envía datos a otro |
| **REST** | Estilo de API que usa los métodos HTTP: GET (consultar), POST (crear), PUT/PATCH (actualizar), DELETE (borrar) |
| **Endpoint** | Una dirección concreta de la API, por ejemplo `/api/lugares/` |
| **JSON** | Formato de texto para intercambiar datos, como `{"nombre": "Museo"}` |
| **CRUD** | Crear, consultar (Read), actualizar y eliminar |
| **Modelo** | Clase de Python que representa una tabla de la base de datos |
| **ORM** | Herramienta que permite consultar la base de datos con objetos de Python en vez de escribir SQL |
| **Migración** | Archivo que describe un cambio en las tablas. `makemigrations` lo crea y `migrate` lo aplica |
| **Serializer** | Convierte objetos a JSON y valida los datos que llegan |
| **Servicio** | Capa donde viven las reglas de negocio |
| **Repositorio** | Capa que guarda y consulta datos; es la única que toca la base de datos |
| **Capas** | Organización del código en niveles con una responsabilidad cada uno |
| **MVT** | Modelo, Vista, Plantilla: la arquitectura básica de Django |
| **Expresión regular (regex)** | Patrón que describe qué texto es válido, por ejemplo "solo letras y espacios" |
| **JWT** | Token firmado que prueba que el usuario inició sesión. Se envía en cada petición |
| **Access y refresh** | El access sirve para usar la API (30 min); el refresh sirve para pedir otro access (1 día) |
| **Bearer** | Forma de enviar el token: `Authorization: Bearer <token>` |
| **Borrado lógico** | No eliminar el registro: se marca `activo = False` |
| **Código HTTP** | Número que resume el resultado: 200 correcto, 201 creado, 204 sin contenido, 400 datos inválidos, 401 sin autenticación, 403 prohibido, 404 no existe, 405 método incorrecto |
| **Entorno virtual (venv)** | Carpeta con una copia aislada de Python y sus librerías para este proyecto |
| **pip** | Gestor de paquetes de Python. `pip install nombre` instala una librería |
| **requirements.txt** | Lista de librerías que el proyecto necesita |
| **SQLite** | Base de datos en un archivo; es la que se usa por defecto en este proyecto |
| **PostgreSQL** | Base de datos de servidor; es la que exige el proyecto final |
| **Prueba unitaria** | Prueba de una pieza aislada. Sus dependencias se reemplazan por simulaciones |
| **Prueba de integración** | Prueba varias capas juntas, por ejemplo la API hasta la base de datos |
| **Mock** | Objeto simulado que reemplaza una dependencia real en una prueba |
| **SimpleTestCase** | Clase de pruebas de Django que no usa base de datos |
| **APITestCase** | Clase de pruebas de DRF para probar la API con un cliente HTTP simulado |
| **Postman, Thunder Client, Newman** | Herramientas para enviar peticiones a la API; Newman ejecuta colecciones de Postman desde la terminal |
| **Git** | Control de versiones del código |
| **Rama** | Línea de trabajo separada para hacer cambios sin tocar la principal |
| **Commit** | Versión guardada del código con un mensaje |
| **Pull request** | Propuesta para revisar e integrar una rama en otra |

---

## 3. Instalación y ejecución paso a paso (Windows, PowerShell)

Necesitas Git, Python, VS Code y un navegador. Para las pruebas de JavaScript también Node.js.

### 3.1 Comprobar las herramientas

```powershell
git --version
python --version
node --version
```

Cada comando muestra la versión instalada. Si alguno dice que no se reconoce, esa herramienta no está instalada.

### 3.2 Entrar a la carpeta del proyecto

```powershell
cd "$env:USERPROFILE\Desktop\Django\proyecto final\ProyectoFinalDjango"
```

`cd` cambia de carpeta. `$env:USERPROFILE` es tu carpeta de usuario, y las comillas protegen el espacio de "proyecto final".

### 3.3 Crear el entorno virtual

```powershell
python -m venv .venv
```

Crea la carpeta oculta `.venv` con un Python aislado. Solo se hace una vez.

### 3.4 Activarlo

```powershell
.\.venv\Scripts\Activate.ps1
```

Cuando está activo, el inicio de la línea muestra `(.venv)`. Debes activarlo en cada terminal nueva.

Si PowerShell dice que los scripts están bloqueados:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Eso solo cambia la política en esa terminal; no queda guardado.

### 3.5 Instalar las librerías

```powershell
python -m pip install -r requirements.txt
```

`-r requirements.txt` instala todo lo de la lista: Django, Django REST Framework, SimpleJWT y psycopg2 (para PostgreSQL).

### 3.6 Crear las tablas

```powershell
python manage.py migrate
```

Aplica las migraciones y crea las tablas en la base de datos.

### 3.7 Crear un usuario para iniciar sesión

```powershell
python manage.py createsuperuser
```

Pide usuario, correo y contraseña. Al escribir la contraseña no se ven caracteres: es normal.
Cada computador crea sus propios usuarios; la base local no se sube a Git.

### 3.8 Cargar datos de ejemplo

```powershell
python manage.py cargar_lugares_demo
python manage.py cargar_tradiciones_demo
python manage.py cargar_rutas_demo
python manage.py cargar_eventos_demo
```

Son comandos propios del proyecto y deben ir en ese orden: las rutas necesitan lugares, y los eventos necesitan lugares y tradiciones.
Crean registros ficticios y no los duplican si los repites.

### 3.9 Encender el servidor

```powershell
python manage.py runserver 8001
```

Deja esa terminal abierta mientras uses la aplicación. El número es el puerto.

### 3.10 Abrir en el navegador

| Dirección | Qué muestra |
| --- | --- |
| `http://127.0.0.1:8001/` | Lugares culturales |
| `http://127.0.0.1:8001/tradiciones/` | Tradiciones locales |
| `http://127.0.0.1:8001/rutas/` | Rutas culturales |
| `http://127.0.0.1:8001/eventos/` | Eventos culturales |
| `http://127.0.0.1:8001/reservas/` | Reservas |
| `http://127.0.0.1:8001/admin/` | Administrador de Django |

Para apagar el servidor, pulsa `Ctrl + C` en su terminal.

### 3.11 Direcciones de la API

Todas llevan barra final `/`.

| Ruta | Métodos |
| --- | --- |
| `/api/token/` | POST: iniciar sesión (usuario y contraseña) |
| `/api/token/refresh/` | POST: renovar el access con el refresh |
| `/api/lugares/` | GET listar, POST crear |
| `/api/lugares/ID/` | GET, PUT, PATCH, DELETE |
| `/api/tradiciones/` | GET listar, POST crear |
| `/api/tradiciones/ID/` | GET, PUT, PATCH, DELETE |
| `/api/rutas/` y `/api/rutas/ID/` | Igual que los anteriores |
| `/api/eventos/` y `/api/eventos/ID/` | Igual que los anteriores |
| `/api/reservas/` y `/api/reservas/ID/` | GET, POST; en el detalle GET, PUT, PATCH y DELETE (cancela) |

Opciones: `?incluir_inactivos=1` en lugares y eventos, `?incluir_inactivas=1` en tradiciones y rutas, y `?incluir_canceladas=1` en reservas.
Las operaciones de turismo necesitan el encabezado `Authorization: Bearer TU_ACCESS`.

---

## 4. Comandos de pruebas

```powershell
python manage.py check
```
Revisa que la configuración no tenga errores.

```powershell
python manage.py makemigrations --check --dry-run
```
Comprueba que no hay cambios de modelos sin migración. No crea nada.

```powershell
python manage.py test
```
Corre todas las pruebas de Django.

```powershell
python manage.py test turismo.test_unitarias
```
Corre solo las pruebas unitarias aisladas.

```powershell
node --test tests/sesion.test.cjs
```
Corre las pruebas de JavaScript con Node.

Resultado de la última revisión (8 de diciembre de 2026), con `main`, `test_unitarias.py` y el módulo de reseñas juntos:
**166 pruebas de Django aprobadas, 1 omitida** (la omitida es la de concurrencia de reservas, que solo se puede ejecutar en PostgreSQL)
y **24 de JavaScript aprobadas**. Solo con `main` y `test_unitarias.py` eran 138 de Django y 20 de JavaScript. Cada módulo nuevo agrega pruebas, así que el número cambiará.

Las pruebas unitarias aisladas que ya trae `main` están en `test_rutas.py`, `test_eventos.py` y `test_reservas.py`
(clases `...ServiceUnitTests`, con repositorio falso y fecha inyectada). `test_unitarias.py` cubre lugares, tradiciones y textos.

---

## 5. Cómo pasar a PostgreSQL

El proyecto usa SQLite si no le dices otra cosa. El requisito del proyecto final exige PostgreSQL.

1. Instala PostgreSQL y comprueba que el servicio está activo. Anota el **puerto** (normalmente 5432; si hay dos versiones instaladas, puede ser 5433).
2. En pgAdmin crea una base, por ejemplo `db_turismo`.
3. En esa base ejecuta:

```sql
CREATE SCHEMA IF NOT EXISTS api_rest;
```

4. En la terminal donde correrás Django:

```powershell
$env:DB_ENGINE = 'postgresql'
$env:DB_NAME = 'db_turismo'
$env:DB_USER = 'postgres'
$env:DB_HOST = 'localhost'
$env:DB_PORT = '5432'
$clavePostgres = Read-Host 'Clave de PostgreSQL' -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new('', $clavePostgres).Password
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 8001
```

Qué hace cada línea:

- `$env:NOMBRE = 'valor'` crea una variable de entorno que `settings.py` lee con `os.environ.get`.
- `Read-Host ... -AsSecureString` pide la clave sin mostrarla, para que no quede escrita en pantalla.
- Las variables duran solo en esa terminal. El proyecto no carga automáticamente un archivo `.env`.

Notas importantes:

- **No escribas tu contraseña en archivos que subas a Git ni en capturas.**
- SQLite y PostgreSQL son bases separadas: cambiar de una a otra no copia usuarios ni datos.
- Si ves el error `UnicodeDecodeError ... 0xf3` al conectar, PostgreSQL está devolviendo un mensaje en español que Python no puede leer. Casi siempre significa clave incorrecta, puerto incorrecto o servidor apagado. Para ver el mensaje real puedes probar `$env:PGCLIENTENCODING = 'WIN1252'`.
- Después de migrar, ejecuta las pruebas y deja evidencia de que se usó PostgreSQL de verdad.

---

## 6. Git y GitHub paso a paso

Reglas del equipo: una rama por integrante, commits con tu propio usuario y nunca `force push`.

### 6.1 Configurar tu identidad (solo en este repositorio)

```powershell
git config user.name "Tu nombre"
git config user.email "tu_correo_de_github"
```

### 6.2 Ver en qué rama estás y qué cambió

```powershell
git branch --show-current
git status
```

### 6.3 Crear tu rama

```powershell
git switch -c palencia-florez
```

`switch -c` crea la rama y se pasa a ella.

### 6.4 Guardar y subir tu trabajo

```powershell
git add docs turismo
git diff --cached --stat
git commit -m "Describe lo que hiciste"
git push -u origin palencia-florez
```

- `git add` prepara los archivos para el commit.
- `git diff --cached --stat` resume qué se va a guardar. Revísalo antes del commit.
- `git commit` crea la versión con un mensaje claro.
- `git push -u origin palencia-florez` sube la rama a GitHub. La primera vez abre el navegador para iniciar sesión.

### 6.5 Traer cambios de otras ramas

```powershell
git fetch origin
git merge origin/main
```

Hazlo cuando `main` ya tenga la base acordada. Si hay conflictos, conserva los cambios de todos. Revisa con cuidado
`models.py`, `urls.py`, el menú y las migraciones. Si Django detecta dos ramas de migraciones, usa
`python manage.py makemigrations --merge`. No borres migraciones ya publicadas.

### 6.6 Qué NO se sube

`.venv`, `db.sqlite3`, `.env`, contraseñas, tokens y los archivos locales de Thunder o Postman. El archivo `.gitignore`
ya excluye los principales.

---

## 7. Mapa de archivos

| Ruta | Para qué sirve |
| --- | --- |
| `manage.py` | Punto de entrada de los comandos de Django (`runserver`, `migrate`, `test`) |
| `requirements.txt` | Librerías necesarias |
| `.gitignore` | Archivos que Git debe ignorar |
| `config/settings.py` | Configuración: apps, base de datos, JWT, idioma, zona horaria |
| `config/urls.py` | Tabla de direcciones: qué vista o API atiende cada URL |
| `config/wsgi.py`, `config/asgi.py` | Puntos de entrada para servidores web; no se modifican en este avance |
| `turismo/models.py` | Modelos `LugarCultural`, `Tradicion`, `RutaCultural`, `ParadaRuta`, `EventoCultural` y `Reserva` |
| `turismo/textos.py` | Función para comparar nombres sin importar mayúsculas ni espacios |
| `turismo/serializers/` | Validación y conversión a JSON |
| `turismo/service/` | Reglas de negocio |
| `turismo/repository/` | Consultas y guardado con el ORM |
| `turismo/api/` | Los endpoints (GET, POST, PUT, PATCH, DELETE) |
| `turismo/views.py` | Entrega las dos pantallas HTML |
| `turismo/admin.py` | Administrador de Django, con el borrado físico bloqueado |
| `turismo/apps.py` | Configuración de la app |
| `turismo/migrations/` | Historial de cambios de tablas (0001 lugares, 0002 tradiciones, 0003 rutas, 0004 eventos, 0005 reservas) |
| `turismo/templates/turismo/` | `base.html` (estructura común), `inicio.html` (lugares), `tradiciones.html`, `rutas.html`, `eventos.html`, `reservas.html` |
| `turismo/static/turismo/` | `lugares.js`, `tradiciones.js`, `rutas.js`, `eventos.js`, `reservas.js`, `estilos.css` y Bootstrap local |
| `turismo/management/commands/` | Comandos que cargan datos de ejemplo |
| `turismo/tests.py` | Pruebas de API de lugares |
| `turismo/test_tradiciones.py` | Pruebas de API de tradiciones |
| `turismo/test_regresiones.py` | Pruebas de errores ya corregidos |
| `turismo/test_rutas.py`, `test_eventos.py`, `test_reservas.py` | Pruebas unitarias del servicio (repositorio falso) y de API de cada módulo; en reservas, además, una de concurrencia |
| `turismo/test_unitarias.py` | Pruebas unitarias aisladas con mocks de lugares, tradiciones y textos |
| `tests/sesion.test.cjs` | Pruebas de JavaScript con Node |
| `customers/` | Práctica anterior de clientes y tipos de documento; no pertenece al turismo |
| `thunder/`, `postman/`, `API Django - practica/` | Peticiones de prueba de la API |
| `docs/` | Guías: demo de Thunder, revisión de bugs, `AVANCE_RUTAS.md`, `AVANCE_EVENTOS.md`, `AVANCE_RESERVAS.md`, guion y esta guía |

---

## 8. Explicación del código, archivo por archivo

### 8.1 `turismo/models.py`

Define las tablas.

```python
from django.core.validators import RegexValidator, MinLengthValidator
from django.db import models
```
Importa los validadores y las herramientas para definir modelos.

```python
class LugarCultural(models.Model):
```
Una clase que hereda de `models.Model` se convierte en una tabla.

```python
nombre = models.CharField(max_length=140, validators=[RegexValidator(regex=..., message=...)])
```
Texto de hasta 140 caracteres. El `RegexValidator` exige que empiece con letra o número y solo contenga letras
(con tildes y ñ), números y signos comunes. Si no cumple, muestra el mensaje.

```python
municipio = models.CharField(max_length=100, validators=[RegexValidator(...)])
```
Texto de hasta 100 caracteres. Solo letras y espacios (también apóstrofes y guiones entre palabras).

```python
direccion = models.CharField(max_length=200, blank=True)
```
Opcional: `blank=True` permite dejarlo vacío.

```python
descripcion = models.TextField(max_length=2000, validators=[MinLengthValidator(20)])
```
Texto largo de 20 a 2000 caracteres.

```python
activo = models.BooleanField(default=True)
```
Marca para el borrado lógico. Todo registro nuevo nace activo.

```python
def __str__(self): return self.nombre
```
Qué texto se muestra cuando se imprime el objeto, por ejemplo en el administrador.

`Tradicion` tiene lo mismo más:

- `TIPOS`: lista de opciones válidas (`danza`, `gastronomia`, `artesania`, `celebracion`, `relato`).
- `tipo = models.CharField(max_length=20, choices=TIPOS)`: solo acepta una de esas opciones.
- `epoca`: texto opcional.
- `lugar = models.ForeignKey(LugarCultural, on_delete=models.PROTECT, null=True, blank=True)`: relación con un lugar.
  `PROTECT` impide borrar un lugar que tenga tradiciones; `null=True` permite que no tenga lugar.

### 8.2 `turismo/textos.py`

```python
def clave_texto(texto):
    return ' '.join(texto.split()).casefold()
```
- `texto.split()` separa por espacios y elimina los repetidos.
- `' '.join(...)` los vuelve a unir con un solo espacio.
- `.casefold()` pasa a minúsculas de forma completa, incluso con tildes.
Resultado: "  Casa   de la CULTURA " y "casa de la cultura" producen la misma clave. Se conserva la diferencia entre una letra con tilde y una sin tilde.

### 8.3 `turismo/repository/lugares_repository.py`

La capa que habla con la base de datos.

```python
def listar(self, incluir_inactivos=False):
    lugares = LugarCultural.objects.order_by('nombre', 'id')
    if not incluir_inactivos:
        lugares = lugares.filter(activo=True)
    return lugares
```
Trae los lugares ordenados por nombre. Si no se piden inactivos, filtra solo los activos.

```python
def buscar(self, id):
    return LugarCultural.objects.filter(pk=id).first()
```
Busca por clave primaria. `.first()` devuelve el objeto o `None` si no existe.

```python
def buscar_repetido(self, nombre, municipio, excluir_id=None):
```
Revisa todos los lugares (excepto el que se está editando) y compara nombre y municipio con `clave_texto`. Devuelve `True` si ya existe.
Recorre los registros en Python porque SQLite no compara bien mayúsculas con tildes. Funciona para pocos datos; con muchos habría que medirlo.

```python
def tiene_tradiciones(self, lugar):
    return lugar.tradicion_set.exists()
```
`tradicion_set` es la relación inversa que crea Django; `.exists()` responde si hay al menos una tradición.

```python
def crear(self, **data): return LugarCultural.objects.create(**data)
def actualizar(self, lugar, **data):
    for campo, valor in data.items(): setattr(lugar, campo, valor)
    lugar.save()
def desactivar(self, lugar):
    lugar.activo = False
    lugar.save(update_fields=['activo'])
```
Crear guarda un registro nuevo. Actualizar asigna cada campo recibido y guarda. Desactivar solo cambia `activo` y guarda únicamente ese campo.

`tradiciones_repository.py` es igual, con dos diferencias: usa `select_related('lugar')` para traer el lugar en la misma consulta (más eficiente) y su método se llama `buscar_repetida`.

### 8.4 `turismo/service/lugares_service.py`

Aquí viven las reglas de negocio.

```python
def __init__(self):
    self.repository = LugaresRepository()
```
El constructor crea el repositorio. Por eso en las pruebas unitarias se reemplaza esa clase con un mock.

```python
def validar_repetido(self, data, lugar=None):
```
Toma nombre y municipio de los datos nuevos o, si no vienen, del lugar actual. Pregunta al repositorio si ya existe otro igual y,
si existe, lanza `ValueError`.

```python
def crear(self, **data):
    self.validar_repetido(data)
    return self.repository.crear(**data)
```
Primero valida, después guarda.

```python
def actualizar(self, lugar, **data):
    if not lugar.activo: raise ValueError('El lugar esta inactivo y no se puede editar.')
    self.validar_repetido(data, lugar)
    municipio = data.get('municipio', lugar.municipio)
    if clave_texto(municipio) != clave_texto(lugar.municipio) and self.repository.tiene_tradiciones(lugar):
        raise ValueError('No puedes cambiar el municipio ...')
    return self.repository.actualizar(lugar, **data)
```
Reglas: no se edita un lugar inactivo; no se repite nombre y municipio; no se cambia el municipio si hay tradiciones asociadas
(cambiar solo mayúsculas no cuenta como cambio).

`desactivar` delega en el repositorio.

### 8.5 `turismo/service/tradiciones_service.py`

Misma estructura. La validación extra:

```python
lugar = data.get('lugar', tradicion.lugar if tradicion else None)
if lugar:
    mismo_lugar = tradicion is not None and tradicion.lugar_id == lugar.pk
    if not lugar.activo and not mismo_lugar:
        raise ValueError('Solo puedes asociar un lugar activo.')
    if clave_texto(lugar.municipio) != clave_texto(municipio):
        raise ValueError('La tradicion y el lugar deben pertenecer al mismo municipio.')
```
- Un lugar nuevo asociado debe estar activo.
- Si el lugar ya estaba vinculado y se desactivó después, el vínculo histórico se conserva.
- El lugar y la tradición deben ser del mismo municipio.

### 8.6 `turismo/serializers/`

```python
class LugarSerializer(serializers.ModelSerializer):
    class Meta:
        model = LugarCultural
        fields = ['id', 'nombre', 'municipio', 'direccion', 'descripcion', 'activo']
        read_only_fields = ['id', 'activo']
```
`ModelSerializer` crea la validación a partir del modelo (incluidas las expresiones regulares). `read_only_fields` impide que el cliente
cambie `id` o `activo` al enviar datos: para desactivar se usa DELETE.

`TradicionSerializer` agrega dos campos calculados solo de lectura: `lugar_nombre` (nombre del lugar asociado) y `tipo_nombre` (texto legible del tipo).

### 8.7 `turismo/api/lugares_api.py`

Dos clases basadas en `APIView`:

- `LugarListApi`: `get` lista (con `?incluir_inactivos=1` incluye inactivos) y `post` crea.
- `LugarDetailApi`: `get`, `put`, `patch` y `delete` sobre un lugar por `id`.

Flujo de `post`:

```python
serializer = LugarSerializer(data=request.data)
serializer.is_valid(raise_exception=True)
try:
    lugar = LugaresService().crear(**serializer.validated_data)
except ValueError as error:
    return Response({'detail': str(error)}, status=400)
return Response(LugarSerializer(lugar).data, status=201)
```
1. Convierte lo recibido en un serializer.
2. `is_valid(raise_exception=True)` responde 400 automáticamente si el formato es inválido.
3. Llama al servicio. Si una regla de negocio falla, el servicio lanza `ValueError` y la API responde 400 con el mensaje.
4. Si todo sale bien responde 201 con el registro creado.

`put` exige todos los campos obligatorios; `patch` acepta algunos (`partial=True`). Si el id no existe, responde 404.
`delete` llama a `service.desactivar` y responde 204 sin cuerpo.
`tradiciones_api.py` es igual para tradiciones.

### 8.8 `config/urls.py`

Lista `urlpatterns` con un `path(...)` por dirección: pantallas (`''`, `tradiciones/`), API de lugares y tradiciones, administrador,
las rutas de la práctica de clientes y las del token (`api/token/`, `api/token/refresh/`).
`<int:id>` captura un número de la URL y lo pasa a la vista como `id`.

### 8.9 `config/settings.py`

- `BASE_DIR`: carpeta raíz del proyecto.
- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`: configuración local de desarrollo. La clave se lee de una variable de entorno si existe.
  **Antes de publicar el proyecto hay que cambiar la clave y desactivar DEBUG.**
- `INSTALLED_APPS`: apps activas, incluidas `rest_framework`, `customers` y `turismo`.
- `MIDDLEWARE`: capas que procesan cada petición (seguridad, sesión, CSRF, autenticación).
- `TEMPLATES`: dónde buscar las plantillas HTML (`APP_DIRS=True` busca en cada app).
- `DATABASES`: usa PostgreSQL si `DB_ENGINE=postgresql`; si no, SQLite en `db.sqlite3`. `search_path=api_rest,public` fija el esquema.
- `LANGUAGE_CODE = 'es'`, `TIME_ZONE = 'America/Bogota'`, `USE_TZ = True`: idioma, zona horaria y fechas con zona.
- `REST_FRAMEWORK`: usa JWT para autenticar y exige estar autenticado (`IsAuthenticated`) por defecto en toda la API.
- `SIMPLE_JWT`: el access dura 30 minutos y el refresh un día.

### 8.10 `turismo/views.py`, `admin.py` y `apps.py`

- `views.py`: dos funciones, `inicio` y `tradiciones`, que solo devuelven la plantilla HTML. Los datos los pide el JavaScript a la API.
- `admin.py`: registra los dos modelos en el administrador con columnas, filtros y búsqueda. `has_delete_permission` devuelve `False`
  para impedir el borrado físico desde el administrador.
- `apps.py`: nombre de la app (`turismo`).

### 8.11 `turismo/management/commands/`

Cada archivo define una clase `Command`. `handle` se ejecuta con `python manage.py cargar_lugares_demo`.
Usa `get_or_create`, que busca el registro y solo lo crea si no existe, por eso no se duplican al repetir el comando.

### 8.12 Plantillas HTML

- `base.html`: estructura común. `{% load static %}` habilita archivos estáticos; `{% block ... %}` son huecos que cada página rellena;
  `{% url 'inicio' %}` genera la dirección por nombre; contiene el formulario de ingreso, el menú de módulos y el pie.
- `inicio.html` y `tradiciones.html`: `{% extends 'turismo/base.html' %}` heredan la base y rellenan el contenido: formulario,
  tabla, buscador, casilla de inactivos y panel de detalle. Cargan su JavaScript con `defer`, que lo ejecuta después de leer la página.

### 8.13 `turismo/static/turismo/lugares.js`

Se lee en bloques:

| Bloque | Qué hace |
| --- | --- |
| Datos | `lugares` (lista en memoria), `editando` (id que se edita o `null`), clave de la sesión |
| Mensajes | `mostrarMensaje` y `ocultarMensaje` muestran u ocultan la alerta |
| `obtenerSesion` | Lee los tokens guardados en `sessionStorage` y los valida; si están dañados los borra |
| `mostrarPantalla` | Alterna entre la pantalla de ingreso y el panel |
| `cerrarSesion` | Borra la sesión y limpia la pantalla |
| `enviar` | Envuelve `fetch`; si falla la red, lanza un mensaje claro |
| `leerRespuesta` | Lee el JSON; si el servidor devolvió otra cosa, lanza un mensaje claro |
| `peticion` | Envía la petición con `Authorization: Bearer`. Si recibe 401, intenta renovar el token una vez con `/api/token/refresh/`; si no puede, cierra la sesión. Convierte los errores del servidor en texto legible |
| Login | Al enviar el formulario pide el token a `/api/token/`, lo guarda y carga la lista |
| `cargarLugares` | Pide `/api/lugares/?incluir_inactivos=1` y pinta la tabla |
| `textoBusqueda` | Normaliza texto (minúsculas, sin tildes) para buscar |
| `mostrarLugares` | Filtra por buscador y casilla de inactivos, cuenta activos e inactivos, y construye la tabla con botones Ver, Editar y Desactivar |
| `verLugar` | Muestra el detalle |
| `editarLugar` | Carga el lugar en el formulario y cambia los textos a "Editar" |
| Envío del formulario | `POST` si es nuevo y `PUT` si se está editando |
| `desactivarLugar` | Pide confirmación y hace `DELETE` |
| Inicio | Si hay sesión guardada, entra directo al panel |

Por seguridad usa `textContent` y no `innerHTML`, así un nombre con código HTML no se ejecuta.
`tradiciones.js` sigue el mismo diseño y agrega el selector de tipo y el selector de lugar. Ese selector se llena pidiendo `/api/lugares/`,
no muestra lugares inactivos (salvo el que ya estaba vinculado) y, al elegir un lugar, copia su municipio en el formulario.

### 8.14 `turismo/test_unitarias.py`

Pruebas unitarias aisladas.

```python
@patch('turismo.service.lugares_service.LugaresRepository')
class LugaresServiceUnitTests(SimpleTestCase):
```
- `SimpleTestCase`: no usa base de datos.
- `@patch(...)` reemplaza durante la prueba la clase `LugaresRepository` por un mock. El mock llega a cada prueba como `repo_clase`.

```python
repo = repo_clase.return_value
repo.buscar_repetido.return_value = True
with self.assertRaises(ValueError):
    LugaresService().crear(...)
repo.crear.assert_not_called()
```
- `return_value` es el objeto que devuelve el mock al crearse el repositorio.
- Se le dice al mock qué responder (aquí "ya existe").
- `assertRaises` comprueba que el servicio lance el error.
- `assert_not_called` comprueba que no se guardó nada.

Las funciones `un_lugar()` y `una_tradicion()` crean objetos simples con `SimpleNamespace` para no tocar la base de datos.
Cubren: textos, duplicados, lugar inactivo, cambio de municipio, lugar de otro municipio, vínculo histórico y baja lógica.

### 8.15 Otras pruebas

- `tests.py`, `test_tradiciones.py`, `test_regresiones.py`: usan `APITestCase` y `force_authenticate`. Prueban la API completa con base de datos temporal:
  autenticación (401), login JWT, CRUD, regex, descripciones, duplicados, baja lógica y errores 404.
- `tests/sesion.test.cjs`: ejecuta el JavaScript en un entorno simulado de Node para probar el manejo de sesión, con `sessionStorage` y `fetch` falsos.

### 8.16 Módulos rutas, eventos y reservas (en `main`)

Siguen el mismo recorrido (API, serializer, servicio, repositorio, modelo) que lugares. Lo nuevo de cada uno:

**Rutas** (`RutaCultural` y `ParadaRuta`): una ruta agrupa varios lugares con un orden. `ParadaRuta` es la tabla intermedia
(ruta, lugar, orden) y se declara con `ManyToManyField(LugarCultural, through='ParadaRuta')`. Reglas: al menos un lugar, sin repetir
lugares en la misma ruta, lugares activos y del mismo municipio de la ruta, duración de 1 a 1440 minutos, sin repetir nombre y municipio.
El `DELETE` desactiva la ruta y conserva sus paradas.

**Eventos** (`EventoCultural`): nombre, descripción, lugar, tradición opcional, `fecha_hora`, `cupos_totales` (1 a 10000) y `precio` (decimal
con dos posiciones). Reglas: la fecha debe ser futura al programar (se compara como fecha con zona horaria, no como texto), el lugar debe
estar activo, no se pueden dejar menos cupos que los ocupados por reservas confirmadas, y un evento con reservas confirmadas no se desactiva.
La respuesta calcula `cupos_ocupados`, `cupos_disponibles` y `realizado`.

**Reservas** (`Reserva`): evento, usuario, cantidad (1 a 10), estado (`confirmada` o `cancelada`), fecha de creación y `activo`.

```python
def __init__(self, repository=None, ahora=None):
    self.repository = repository or ReservasRepository()
    self.ahora = ahora or timezone.now
```
El servicio recibe, opcionalmente, un repositorio y una función de fecha. En producción usa los reales; en las pruebas se inyectan unos
falsos. Esto se llama **inyección de dependencias** y es lo que permite probar sin base de datos y con una fecha fija.

```python
with self.repository.transaccion():
    evento = self.repository.bloquear_evento(evento.pk)
    self.validar_evento(evento)
    ...
    self.validar_cupos(evento, cantidad)
    return self.repository.crear(...)
```
- `transaccion()` envuelve todo en `transaction.atomic`: o se guarda todo o no se guarda nada.
- `bloquear_evento` bloquea la fila del evento (`select_for_update`) mientras se cuentan los cupos. Así dos personas que reservan a la vez
  no pueden pasarse de los cupos. **Esto solo funciona en PostgreSQL**; SQLite no bloquea filas.
- `validar_evento` rechaza eventos inactivos o ya realizados.
- `validar_cupos` calcula `cupos_totales - cupos ocupados` y rechaza si la cantidad pedida es mayor.
- Una persona solo puede tener una reserva confirmada por evento. Para cambiar cupos se edita la cantidad.
- `cancelar` es idempotente: repetirlo no cambia nada, así los cupos no se liberan dos veces.
- El usuario sale siempre de `request.user`; si el cliente envía otro, se ignora. Cada persona ve solo sus reservas y el administrador (`is_staff`) ve todas.

Actualizacion al 11 de diciembre de 2026: `ReservasSimultaneasTests` se ejecuto en PostgreSQL y aprobo. La suite posterior registro 166 pruebas aprobadas, sin omisiones. k6 ya tiene una medicion documentada en `docs/PRUEBAS_RENDIMIENTO.md`. La cobertura Python es 97.19% de lineas y 96.43% de ramas. SonarQube se ejecuto en local; Quality Gate OK y cero bugs, vulnerabilidades o code smells activos. Los detalles estan en `docs/SONAR_COBERTURA.md`.

### 8.17 `customers/`

Práctica anterior del curso de Django REST con el mismo diseño en capas: `TypeDocument` y `Customer` con correo y documento únicos y
estado `'1'` o `'0'`. No forma parte de los módulos de turismo, pero se conserva como ejemplo.

---

## 9. Cómo agregar un módulo nuevo

1. Acordar campos, relaciones, direcciones y reglas con el equipo.
2. Agregar el modelo en `turismo/models.py`, con el campo `activo`.
3. Ejecutar `python manage.py makemigrations turismo` y revisar el archivo creado.
4. Crear el repositorio, el servicio, el serializer y la API siguiendo el módulo de lugares.
5. Registrar las URLs en `config/urls.py` y comprobar que exigen JWT.
6. Crear la plantilla (extiende `base.html`) y su JavaScript.
7. Agregar el enlace al menú de `base.html`.
8. Manejar estados de carga, errores y formulario vacío.
9. Probar crear, consultar, PUT/PATCH y DELETE lógico desde la pantalla y desde Postman o Thunder.
10. Agregar pruebas, documentar el cambio y abrir un pull request.

Un módulo termina cuando su API y su pantalla funcionan juntas, las reglas se cumplen con peticiones directas y hay pruebas y evidencia.

---

## 10. Estado y pendientes

| Parte | Estado |
| --- | --- |
| Login y renovación JWT | Hecho |
| Lugares y tradiciones | Hecho, con pantallas y validaciones |
| Rutas, eventos y reservas | Hecho, integrado en `cristian-serrano` y en `main` hasta el ultimo merge del equipo |
| Reseñas | Hecho (API, pantalla y pruebas); integrado en `main` |
| Pruebas Django | 166 aprobadas en PostgreSQL, sin omisiones (ultima ejecucion documentada) |
| Pruebas JavaScript | 24 aprobadas |
| PostgreSQL | Probado en este equipo; la prueba de concurrencia de reservas aprobo |
| Cypress | Hecho: 6 pruebas aprobadas (ultima ejecucion documentada) |
| Postman/Newman | Hecho: 40 peticiones y 133 validaciones sin fallos (ultima ejecucion documentada) |
| Rendimiento con k6 | Hecho: primera medicion; alcance limitado documentado en `docs/PRUEBAS_RENDIMIENTO.md` |
| SonarQube | Ejecutado localmente; Quality Gate OK, cobertura Python importada y hallazgos corregidos |
| Documento PDF en APA 7 | Pendiente |

Limitaciones conocidas, para documentarlas con honestidad:

- La comprobación de duplicados recorre los registros en Python. No está medido su rendimiento con muchos datos.
- No hay protección contra dos creaciones simultáneas del mismo registro; haría falta una restricción en PostgreSQL.
- Hay controles de autoria para reservas y resenas; el catalogo cultural no tiene roles de editor separados.
- La configuración actual es de desarrollo local.

Regla para las pruebas: no inventar tiempos, porcentajes de cobertura, resultados de SonarQube ni capturas de herramientas que no se hayan ejecutado.
Por cada prueba documenta caso, datos, resultado esperado, resultado obtenido, fecha y entorno, evidencia y conclusión.
