# Rutas con Historia: guia desde cero para Cristian

Esta guia explica el proyecto que ya tienes. Estado revisado el 10 de diciembre
de 2026 en la rama `cristian-serrano`, commit de codigo `840fcf3`.
No necesitas memorizar todo: empieza por las secciones 1 a 5 y ensaya el CRUD.

## 1. Si la profesora dice: abre el CRUD

CRUD significa crear, consultar, actualizar y eliminar registros. No es el
nombre de un archivo. En este proyecto el codigo de un CRUD esta repartido entre
una pantalla, JavaScript y varios archivos de Python.

Hay tres cosas diferentes que te puede pedir:

| Lo que pide | Lo que debes abrir |
| --- | --- |
| Muestrame el CRUD funcionando | El navegador en http://127.0.0.1:8001/ |
| Muestrame las peticiones del CRUD | Thunder Client o Postman; usar las rutas /api/lugares/ |
| Muestrame el codigo del CRUD | VS Code, empezando por turismo/api/lugares_api.py |
| Muestrame el frontend | turismo/templates/turismo/inicio.html y turismo/static/turismo/lugares.js |
| Muestrame las tablas | turismo/models.py; en la base estan los registros |
| Muestrame las pruebas | Los archivos test de turismo y los comandos de la seccion 12 |

Si no sabes cual quiere, puedes decir: "Le muestro primero el formulario y
despues la peticion y el archivo que la atiende".

## 2. Palabras basicas

| Palabra | Que significa aqui |
| --- | --- |
| Proyecto | Toda la carpeta DjangoVideos con codigo, configuracion y pruebas |
| Modulo | Una parte del sistema, por ejemplo lugares o reservas |
| Frontend | Pantallas, formularios, botones y su JavaScript |
| Backend | Python y Django, que reciben peticiones y aplican reglas |
| API | Direcciones que permiten consultar o enviar datos al backend |
| REST | Forma de organizar la API por recursos y operaciones HTTP |
| HTTP | Protocolo usado para enviar la peticion y recibir la respuesta |
| JSON | Texto estructurado usado para intercambiar datos |
| Endpoint | Una direccion concreta de la API, por ejemplo /api/lugares/ |
| Base de datos | Donde quedan guardados los registros |
| Modelo | Clase que describe los campos de una tabla y sus relaciones |
| Registro | Una fila guardada, por ejemplo un museo |
| Campo | Un dato del registro, por ejemplo nombre o municipio |
| ID | Numero que identifica un registro dentro de su tabla |
| Terminal | Ventana donde escribes comandos: PowerShell |
| Servidor | Programa que queda esperando peticiones; aqui Django |
| Puerto | Numero de entrada a un servicio en tu computador |
| Dependencia | Biblioteca que el proyecto necesita instalar |
| Git | Herramienta que guarda el historial de cambios |
| GitHub | Servicio donde comparten el repositorio |
| Rama o branch | Linea de trabajo; la tuya es cristian-serrano |
| Commit | Punto guardado del historial del codigo |
| Pull Request | Propuesta para integrar una rama en otra |
| JWT | Token firmado que la API usa para autenticar las peticiones |
| Migracion | Archivo que describe un cambio en las tablas |

`127.0.0.1` y `localhost` se refieren a tu computador. No son una pagina publica.
8000 es el puerto de tu otro proyecto; usamos 8001 para esta aplicacion y 8002
para el servidor de pruebas. PostgreSQL usa 5433 en tu equipo. Son cosas distintas.

## 3. Cuantos CRUD tenemos

Hay **6 CRUD de turismo**, completos en API, con pantallas y baja logica.

| Modulo | Que administra | Pantalla | API |
| --- | --- | --- | --- |
| Lugares | Museos, plazas y otros espacios | / | /api/lugares/ |
| Tradiciones | Danza, gastronomia, artesania, celebraciones y relatos | /tradiciones/ | /api/tradiciones/ |
| Rutas | Recorridos con lugares en un orden | /rutas/ | /api/rutas/ |
| Eventos | Actividades con fecha, lugar, precio y cupos | /eventos/ | /api/eventos/ |
| Reservas | Cupos que un usuario aparta para un evento | /reservas/ | /api/reservas/ |
| Resenas | Comentarios y calificaciones de eventos pasados con reserva | /resenas/ | /api/resenas/ |

No se cuenta un CRUD por archivo, boton ni peticion. El login no es un septimo
CRUD: es autenticacion. `ParadaRuta` es una tabla intermedia de rutas y lugares,
no otro CRUD independiente. `customers/` es un ejercicio anterior que se conserva;
no lo uses para justificar los seis del proyecto de turismo.

Todas esas direcciones se completan con http://127.0.0.1:8001.

## 4. Encenderlo en tu computador

1. Abre PowerShell.
2. Entra a la carpeta:

```powershell
cd C:\Users\crist\OneDrive\Documentos\DjangoVideos
```

3. Escribe:

```powershell
.\scripts\iniciar.ps1 -Base postgres
```

El script activa el entorno Python, lee tu conexion de `.env`, inicia tu
PostgreSQL local si hace falta, aplica migraciones y enciende Django en 8001.
Deja esa terminal abierta: que parezca esperando es normal, el servidor esta
trabajando. Se detiene con Ctrl+C en ESA terminal.

4. Abre el navegador y escribe http://127.0.0.1:8001/.
5. Inicia sesion con tu usuario Django y su clave anterior.

No abras `inicio.html` con doble clic: es una plantilla de Django y necesita
el servidor. No tienes que encender React ni ejecutar npm start.

Si PowerShell bloquea los scripts, este comando permite ejecutar el arranque
solo en ese nuevo proceso, sin cambiar permanentemente la politica del equipo:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\iniciar.ps1 -Base postgres
```

Si no existe un usuario en una base nueva:

```powershell
. .\scripts\entorno.ps1 -Base postgres
python manage.py createsuperuser
```

`createsuperuser` crea la cuenta. No muestra la clave mientras la escribes.
El login de la pantalla inicia sesion con esa cuenta; no crea cuentas nuevas.

## 5. Mostrar el CRUD de lugares en la pantalla

Esta es la demostracion mas sencilla. Hazla con datos que puedas desactivar.

### Crear: C

1. Entra a Lugares culturales.
2. Llena el formulario con un nombre nuevo, por ejemplo `Museo Demo 101`.
3. Municipio: `Municipio de ejemplo`.
4. Direccion: `Calle 10 numero 5`.
5. Descripcion: `Espacio de ejemplo para conocer la historia de nuestra comunidad.`
6. Pulsa Guardar lugar.
7. Comprueba que aparece en la tabla.

La descripcion necesita minimo 20 caracteres. Si repites un nombre ya usado
en ese municipio, incluso inactivo, el sistema lo rechaza. En otro ensayo usa
102, 103, etcetera para distinguir tus registros.

### Consultar: R

La tabla muestra los registros. Busca el nombre y pulsa Ver para consultar
el detalle. Consultar incluye listar todos y consultar uno.

### Actualizar: U

Pulsa Editar en ese registro, cambia la direccion y pulsa Guardar cambios.
Comprueba el dato con Ver. No estas creando otro museo: estas cambiando el mismo ID.

### Eliminar: D, con borrado logico

Pulsa Desactivar y acepta la confirmacion. El lugar deja de aparecer entre
los activos. Marca Ver inactivos para comprobar que el registro sigue guardado.

Puedes explicar: "Tenemos borrado logico: cambiamos activo a False, conservamos
el ID y la informacion y lo ocultamos de la lista normal".

No busques el boton Restaurar: no hay una operacion de restauracion implementada.
En reservas, eliminar se llama Cancelar y libera cupos si el evento aun es futuro.
Las reglas pueden impedir editar o borrar ciertos registros; eso es parte del
negocio y no significa que falte la operacion del CRUD.

## 6. Mostrar exactamente el mismo CRUD por Thunder Client

El navegador usa la API por detras. Thunder permite enviar las peticiones a mano.
La pantalla y Thunder son dos formas de hablar con el mismo backend.

### Abrir la herramienta

1. Abre VS Code con la carpeta DjangoVideos.
2. En la barra izquierda abre Thunder Client, el icono del rayo.
3. Pulsa New Request.
4. El selector GET/POST es el metodo; a su lado va la URL.
5. Body es lo que envias. Response es lo que recibes. Send ejecuta la peticion.

### Primero obtener el token

Metodo POST, URL:

```text
http://127.0.0.1:8001/api/token/
```

En Auth elige None. En Body elige JSON y escribe TUS credenciales:

```json
{
  "username": "TU_USUARIO",
  "password": "TU_CLAVE"
}
```

Pulsa Send. Una respuesta correcta tiene estado 200 y campos `access` y `refresh`.
Copia el valor de `access`, sin comillas. No copies toda la respuesta.

En CADA nueva peticion protegida abre Auth, elige Bearer y pega ese valor. No
escribas otra vez la palabra Bearer dentro del campo. No pongas el JWT en la URL.

### Crear por API

POST http://127.0.0.1:8001/api/lugares/, con Auth Bearer y Body JSON:

```json
{
  "nombre": "Museo API 101",
  "municipio": "Municipio de ejemplo",
  "direccion": "Calle 10 numero 5",
  "descripcion": "Espacio de ejemplo para conocer la historia de nuestra comunidad."
}
```

Pulsa Send: esperas 201 Created. Copia el numero `id` de la respuesta.
En los ejemplos siguientes, reemplaza ID por ese numero; no escribas las letras ID.

### Consultar por API

GET http://127.0.0.1:8001/api/lugares/ lista los activos.

GET http://127.0.0.1:8001/api/lugares/ID/ muestra el registro concreto.

Elige Body None para estos GET. Esperas 200 OK.

### Actualizar por API

PATCH http://127.0.0.1:8001/api/lugares/ID/, Body JSON:

```json
{
  "direccion": "Calle 20 numero 8"
}
```

Esperas 200. PATCH permite mandar solo lo que cambia.
PUT tambien esta disponible, pero espera los campos obligatorios del recurso;
para demostrar PUT puedes enviar el JSON completo de creacion con la nueva direccion.

### Eliminar por API y demostrar la baja logica

DELETE http://127.0.0.1:8001/api/lugares/ID/, Body None.

Esperas 204 No Content. Que no haya JSON en esta respuesta es correcto.

Despues GET http://127.0.0.1:8001/api/lugares/ID/ permite ver `activo: false`.
Tambien puedes listar con http://127.0.0.1:8001/api/lugares/?incluir_inactivos=1.
Ese parametro es de lugares; otros modulos usan variantes como incluir_inactivas
o incluir_canceladas.

### Probar una validacion

Repite la creacion con un nombre distinto y `municipio: "Bogota123"`.
Esperas 400 porque el municipio no admite numeros. Esto demuestra una validacion
del backend, independientemente de lo que haga el formulario.

### Entender los codigos de respuesta

| Codigo | Significado habitual aqui |
| --- | --- |
| 200 | Consulta, login o actualizacion correctos |
| 201 | Registro creado |
| 204 | Baja correcta, sin contenido en la respuesta |
| 400 | Datos invalidos o regla de negocio que impide la operacion |
| 401 | Token ausente, invalido, vencido o credenciales de login incorrectas |
| 403 | Usuario autenticado pero sin permiso para esa operacion |
| 404 | Registro inexistente o no visible para ese usuario |
| 500 | Fallo inesperado del servidor; revisar la terminal |

No puedes copiar una URL protegida al navegador y asumir que enviara el JWT
de Thunder. Son clientes distintos; cada peticion necesita su autorizacion.

## 7. Donde esta cada parte del codigo

En VS Code abre la carpeta completa. Ctrl+P permite escribir una ruta de archivo
para abrirlo sin buscar todas las carpetas. Si esta disponible, `code .` desde
la terminal abre la carpeta actual; tambien puedes usar Archivo > Abrir carpeta.

### Archivos generales

| Archivo | Para que sirve |
| --- | --- |
| manage.py | Punto de entrada a comandos como migrate, test y runserver |
| config/settings.py | Apps, base de datos, idioma, autenticacion JWT y permisos por defecto |
| config/urls.py | Relaciona cada URL con la clase API o vista que la atiende |
| config/wsgi.py y config/asgi.py | Entradas estandar de Django para servidores; no contienen el CRUD |
| requirements.txt | Dependencias Python que instala pip |
| .env.example | Plantilla de conexion, sin tu clave real |
| .env | Tu conexion local; no se sube a Git |
| .gitignore | Archivos y carpetas que Git no debe subir |
| package.json | Herramientas JavaScript de desarrollo y comandos npm |
| package-lock.json | Versiones resueltas de esas dependencias para repetir la instalacion |
| README.md | Presentacion, instalacion y comandos principales |

En requirements: Django es el framework; Django REST Framework ayuda con la API;
SimpleJWT implementa los tokens; psycopg2 conecta Python con PostgreSQL;
python-dotenv lee el archivo .env.

### Modelos, administracion y utilidades

| Archivo | Para que sirve |
| --- | --- |
| turismo/models.py | Los seis modelos principales y la tabla intermedia ParadaRuta |
| turismo/admin.py | Registra los modelos en /admin/ y deshabilita su borrado fisico desde ese panel |
| turismo/views.py | Renderiza las seis pantallas HTML; no recibe el POST de crear lugares |
| turismo/textos.py | Normaliza espacios y mayusculas para comparar nombres |
| turismo/apps.py | Identifica la aplicacion turismo para Django |
| __init__.py de las carpetas Python | Marca paquetes; no es el lugar principal del CRUD |

`/admin/` usa el login administrativo de Django. Es util para inspeccionar
registros, pero los flujos del proyecto estan en las pantallas y API de turismo.
Las reglas de services se ejecutan desde la API; editar directamente modelos
en admin no demuestra que pases por esas reglas. Para la presentacion usa la API.

### Backend: los cuatro archivos de cada modulo

Todas estas rutas parten de `turismo/`:

| Modulo | API | Serializer | Service | Repository |
| --- | --- | --- | --- | --- |
| Lugares | api/lugares_api.py | serializers/lugares_serializer.py | service/lugares_service.py | repository/lugares_repository.py |
| Tradiciones | api/tradiciones_api.py | serializers/tradiciones_serializer.py | service/tradiciones_service.py | repository/tradiciones_repository.py |
| Rutas | api/rutas_api.py | serializers/rutas_serializer.py | service/rutas_service.py | repository/rutas_repository.py |
| Eventos | api/eventos_api.py | serializers/eventos_serializer.py | service/eventos_service.py | repository/eventos_repository.py |
| Reservas | api/reservas_api.py | serializers/reservas_serializer.py | service/reservas_service.py | repository/reservas_repository.py |
| Resenas | api/resenas_api.py | serializers/resenas_serializer.py | service/resenas_service.py | repository/resenas_repository.py |

- API recibe GET, POST, PUT/PATCH o DELETE y devuelve una respuesta HTTP.
- Serializer valida campos y convierte datos entre JSON y objetos de Python/modelos.
- Service decide si la operacion cumple las reglas del negocio.
- Repository consulta y guarda mediante el ORM de Django.
- Model define los campos y restricciones de la tabla; esta en models.py.

No necesitas buscar un archivo `crud.py`: esa separacion es la forma en que esta
organizado este proyecto.

### Frontend: archivo de pantalla y archivo de comportamiento

| Modulo | Plantilla en turismo/templates/turismo/ | JavaScript en turismo/static/turismo/ |
| --- | --- | --- |
| Lugares | inicio.html | lugares.js |
| Tradiciones | tradiciones.html | tradiciones.js |
| Rutas | rutas.html | rutas.js |
| Eventos | eventos.html | eventos.js |
| Reservas | reservas.html | reservas.js |
| Resenas | resenas.html | resenas.js |

`base.html` contiene la estructura comun, menu, formulario de login, mensajes y
pie de pagina. Las otras plantillas la extienden y agregan su formulario y tabla.
`estilos.css` define el aspecto propio. `vendor/bootstrap.min.css` es Bootstrap
local y `vendor/LICENSE-bootstrap` conserva su licencia. Ese CSS de terceros no
es codigo que hayan escrito los integrantes ni el archivo que debes explicar.

### Archivos que cambian la estructura de la base

En `turismo/migrations/`:

| Archivo | Cambio del modulo |
| --- | --- |
| 0001_initial.py | Lugares |
| 0002_tradicion.py | Tradiciones |
| 0003_rutas_culturales.py | Rutas y paradas |
| 0004_eventos_culturales.py | Eventos |
| 0005_reservas.py | Reservas |
| 0006_resenas.py | Resenas |

`makemigrations` genera archivos cuando cambias modelos. `migrate` aplica los
archivos pendientes a la base elegida. Una migracion no es una copia de tus datos.
Al subir Git no se sube automaticamente el contenido de PostgreSQL.

### Comandos de datos de ejemplo

Dentro de `turismo/management/commands/`:

| Archivo | Uso |
| --- | --- |
| cargar_lugares_demo.py | Agrega lugares ficticios |
| cargar_tradiciones_demo.py | Agrega tradiciones ficticias |
| cargar_rutas_demo.py | Agrega una ruta de ejemplo |
| cargar_eventos_demo.py | Agrega eventos con fechas y cupos de ejemplo |
| cargar_resenas_demo.py | Crea un evento pasado y una reserva para TU_USUARIO; no publica una resena por ti |

Se ejecutan como `python manage.py cargar_lugares_demo`, no abriendo el archivo
con doble clic. Crear ejemplos en una base no los crea en la otra.

### Scripts de PowerShell

| Archivo | Uso |
| --- | --- |
| scripts/entorno.ps1 | Activa Python, selecciona postgres/e2e/sqlite y respeta .env |
| scripts/iniciar_postgres.ps1 | Inicia la instalacion portable de PostgreSQL de este equipo |
| scripts/iniciar.ps1 | Prepara la base y deja Django ejecutandose |
| scripts/pruebas.ps1 | Check, migraciones pendientes, pruebas Django y JavaScript |
| scripts/newman.ps1 | Ejecuta la coleccion con las credenciales de pruebas |
| scripts/rendimiento.ps1 | Ejecuta k6 en perfil humo o carga y guarda resultados |

### Archivos que no debes confundir con el proyecto de turismo

- `customers/`: ejercicio anterior, con sus propios modelos, capas y pruebas.
- `.venv/`: Python y bibliotecas de este equipo; se regenera, no se sube.
- `node_modules/`: dependencias npm; se regenera con npm ci, no se sube.
- `__pycache__/` y `.pyc`: cache generado por Python.
- `db.sqlite3`: base alternativa local, no la PostgreSQL actual.
- `.revision/`: logs, copias y credenciales locales; no se sube a Git.
- `Trabajo_API_Django.zip`: archivo de respaldo anterior, no codigo que Django ejecute.
- `.postman/` y configuraciones locales: estado de herramientas, no la logica del negocio.
- `tmp_xuper_review/`: archivos auxiliares ajenos al flujo de turismo; no son un modulo.

## 8. Ejemplo completo: que pasa al pulsar Guardar lugar

```text
Formulario en inicio.html
    -> lugares.js lee los campos y envia POST /api/lugares/
    -> config/urls.py selecciona LugarListApi
    -> lugares_api.py valida con LugarSerializer
    -> LugaresService comprueba que no sea un duplicado
    -> LugaresRepository llama a LugarCultural.objects.create
    -> Django guarda en PostgreSQL
    -> la API devuelve JSON y HTTP 201
    -> JavaScript vuelve a cargar la tabla
```

La respuesta vuelve hacia el navegador. El HTML por si solo no guarda nada
en PostgreSQL. Tampoco JavaScript se conecta directamente a la base.

### Que hace el HTML

En `inicio.html` el formulario tiene `id="form-lugar"` y los campos tienen
identificadores como `nombre`, `municipio`, `direccion` y `descripcion`.
El ID permite que JavaScript encuentre el elemento. Los `required`, `minlength`
y otros atributos ayudan a validar en el navegador; el backend vuelve a validar.

`{% extends 'turismo/base.html' %}` reutiliza la pantalla comun.
`{% static 'turismo/lugares.js' %}` genera la ruta al archivo JavaScript.
`defer` hace que el script espere a que el HTML este preparado.

### Que hace JavaScript

En `lugares.js`:

| Parte | Explicacion |
| --- | --- |
| let lugares = [] | Guarda temporalmente en memoria la lista recibida |
| editando | Indica el ID que se esta editando; null significa crear |
| addEventListener('submit', ...) | Ejecuta una funcion al enviar el formulario |
| evento.preventDefault() | Evita el envio HTML tradicional para usar fetch |
| document.getElementById(...) | Busca un campo o boton en la pantalla |
| .value.trim() | Lee el texto y quita espacios de los extremos |
| JSON.stringify(datos) | Convierte el objeto JavaScript a texto JSON |
| fetch(...) | Envia la peticion HTTP a Django |
| async y await | Permiten esperar la respuesta sin bloquear toda la pantalla |
| mostrarLugares() | Dibuja las filas de la tabla |
| agregarCelda(), document.createElement y textContent | Crean contenido de la tabla sin interpretar el nombre como HTML |

La funcion `peticion()` agrega `Authorization: Bearer ...`, maneja errores y
renueva access con refresh si recibe un 401 y la renovacion es valida.
`obtenerSesion()` lee y valida los tokens guardados en sessionStorage.
Cerrar sesion elimina la sesion del navegador; no hay una lista negra que revoque
todos los JWT ya emitidos en otros clientes.

`cargarLugares()` consulta la API. `verLugar()` consulta el detalle.
`editarLugar()` llena el formulario con el registro seleccionado.
El submit usa POST para crear o PUT para editar.
`desactivarLugar()` confirma y envia DELETE.

### Que hace la URL

En `config/urls.py`:

```python
path('api/lugares/', LugarListApi.as_view(), name='lugares')
```

Relaciona esa direccion con la clase de la API. `as_view()` permite usar la clase
como una vista Django. La ruta con `<int:id>` recibe el numero del registro para
consultarlo, cambiarlo o desactivarlo.

### Que hace la API

En `turismo/api/lugares_api.py`, `LugarListApi` atiende GET y POST.
`LugarDetailApi` atiende GET de un registro, PUT, PATCH y DELETE.

Fragmento real del POST:

```python
serializer = LugarSerializer(data=request.data)
serializer.is_valid(raise_exception=True)
lugar = LugaresService().crear(**serializer.validated_data)
return Response(LugarSerializer(lugar).data, status=status.HTTP_201_CREATED)
```

En el archivo completo la llamada al servicio esta dentro de un try/except
que transforma sus ValueError en respuestas 400.

- `request.data`: lo que mando el cliente.
- `is_valid`: revisa campos; raise_exception pide responder con error si son invalidos.
- `validated_data`: datos despues de validarlos.
- `**`: entrega esos datos como argumentos con nombre a crear.
- `Response`: construye la respuesta para el cliente.
- `201`: indica que se creo un registro.

### Que hace el serializer

`LugarSerializer` hereda de `serializers.ModelSerializer`. Su clase Meta
indica el modelo y los campos que expone. `read_only_fields = ['id', 'activo']`
impide que el cliente asigne el ID o active/desactive por ese formulario de datos;
la baja se hace mediante la operacion DELETE.

Las validaciones definidas en los campos del modelo, como regex o longitud
minima, se incorporan a la validacion del ModelSerializer.

### Que hace el service

`LugaresService.crear()` llama primero a validar_repetido y luego al repositorio.
No permite duplicar el mismo nombre y municipio, comparando espacios y mayusculas.
Al actualizar tampoco permite cambiar el municipio si rompe vinculos con
tradiciones, rutas o eventos. Son reglas del negocio.

`clave_texto()` usa split/join para normalizar espacios y casefold para comparar
mayusculas y minusculas. No elimina tildes: Salon y Salón no son iguales.

### Que hace el repository

```python
return LugarCultural.objects.create(**data)
```

`objects` es el acceso del ORM a los registros del modelo. `create` crea y guarda.
`filter` filtra, `first` devuelve el primero o None, `exists` consulta si hay alguno
y `save` guarda cambios. El ORM traduce estas operaciones a SQL para PostgreSQL.

Para la baja, el archivo hace:

```python
lugar.activo = False
lugar.save(update_fields=['activo'])
```

Por eso no desaparece la fila. `update_fields` indica que solo cambia ese campo.

### Que hace el model

`class LugarCultural(models.Model)` describe una tabla. `CharField` es texto de
longitud limitada, `TextField` es texto mas largo y `BooleanField` es verdadero/falso.
`RegexValidator` comprueba un patron de texto. `default=True` inicia el registro activo.
`__str__` dice que texto mostrar al representar el objeto, por ejemplo en admin.

En Python, `class` define una clase, `def` define una funcion o metodo, `self`
representa el objeto actual, `__init__` es su constructor e `import` trae codigo
de otro archivo o biblioteca. No necesitas memorizar toda la sintaxis para seguir
el recorrido de una peticion.

Otros simbolos que veras: `if` pregunta si se cumple una condicion; `return`
devuelve un resultado; `for` recorre elementos; `try/except` permite manejar
un error esperado. En Python `True`, `False` y `None` significan verdadero,
falso y ausencia de valor. `{}` puede representar un diccionario de campos;
`[]` representa una lista. En JSON se escriben `true`, `false` y `null`.

## 9. Reglas y relaciones de los otros modulos

| Modelo | Campos principales | Relacion |
| --- | --- | --- |
| LugarCultural | nombre, municipio, direccion, descripcion, activo | Lo usan tradiciones, rutas y eventos |
| Tradicion | nombre, municipio, tipo, epoca, descripcion, activo | Puede tener un lugar |
| RutaCultural | nombre, municipio, descripcion, duracion_minutos, activo | Tiene lugares mediante ParadaRuta |
| ParadaRuta | ruta, lugar, orden | Guarda el orden de los lugares en cada ruta |
| EventoCultural | nombre, descripcion, fecha_hora, cupos_totales, precio, activo | Tiene lugar y puede tener tradicion |
| Reserva | evento, usuario, cantidad, estado, creada, activo | Pertenece al usuario que reserva |
| Resena | reserva, calificacion, comentario, creada, activo | Su autor y evento se obtienen de la reserva |

ForeignKey significa relacion con un registro de otra tabla. ManyToMany permite
varios lugares por ruta y varias rutas por lugar. La tabla intermedia guarda
datos adicionales: aqui el orden. PROTECT evita borrar fisicamente registros
que tienen relaciones protegidas.

Al editar una ruta se reemplazan sus filas intermedias de paradas para reflejar
el orden nuevo. Eso no es el DELETE del CRUD de rutas: la baja de RutaCultural
sigue siendo logica. No afirmes que nunca se elimina ninguna fila auxiliar.

### Reglas que puedes explicar con ejemplos

- Tradicion: si se vincula un lugar, debe corresponder al municipio y cumplir
  las reglas de actividad del vinculo.
- Ruta: necesita al menos un lugar; no repite lugares y todos pertenecen al
  municipio de la ruta. El orden de sus IDs determina las paradas.
- Evento: al crearlo o cambiar fecha, la fecha debe ser futura. No permite
  dejar menos cupos que los ya reservados ni desactivar con reservas confirmadas.
- Reserva: cantidad entre 1 y 10; solo eventos activos y futuros; no superar cupos;
  una reserva activa por usuario y evento. El usuario viene del token.
- Resena: reserva propia y activa de evento ya realizado; una resena activa por
  reserva; calificacion entre 1 y 5; comentario minimo de 10 caracteres.

`total` de una reserva se calcula como precio del evento por cantidad. Por
ejemplo, dos cupos a 25000 dan 50000. Es un calculo del serializer; no un dato
que deba enviar el usuario.

El control de cupos usa `transaction.atomic()` y `select_for_update()` en el
repositorio: se comprueban y guardan dentro de una transaccion, bloqueando la
fila consultada para que otras reservas esperen y revisen los cupos actualizados.
PostgreSQL permite probar ese bloqueo; SQLite no tiene el mismo comportamiento.

### Como recorrer los seis modulos en una demostracion

1. Crea un lugar activo; si desactivaste el del primer ensayo, crea otro.
2. Crea una tradicion con el mismo municipio y opcionalmente ese lugar.
3. Crea una ruta seleccionando lugares de ese municipio y su orden.
4. Crea un evento futuro en el lugar, con cupos y precio.
5. En Reservas selecciona el evento, elige cantidad y confirma. Cambia cantidad
   o cancela si necesitas mostrar Update y Delete.
6. Para Resenas usa un evento YA realizado con reserva propia, no el evento futuro.

En la terminal de la base que estes mostrando puedes preparar ejemplos:

```powershell
. .\scripts\entorno.ps1 -Base e2e
python manage.py cargar_lugares_demo
python manage.py cargar_tradiciones_demo
python manage.py cargar_rutas_demo
python manage.py cargar_eventos_demo
python manage.py cargar_resenas_demo TU_USUARIO
```

Reemplaza TU_USUARIO por el nombre real de la cuenta de esa base. Estos comandos
son para la base e2e: abre sus pantallas en 8002. Para cargar ejemplos en la
aplicacion de 8001, selecciona postgres en esa terminal. Son datos ficticios.

### Datos que recibe cada POST de los otros modulos

Los IDs deben existir y estar activos cuando corresponda. En estos ejemplos
`1` y `2` son referencias ilustrativas: reemplazalos por los IDs reales.

Tradiciones, POST /api/tradiciones/:

```json
{
  "nombre": "Tejido Demo 101",
  "municipio": "Municipio de ejemplo",
  "tipo": "artesania",
  "epoca": "Todo el ano",
  "descripcion": "Tradicion de ejemplo para explicar el trabajo artesanal local.",
  "lugar": 1
}
```

Rutas, POST /api/rutas/:

```json
{
  "nombre": "Ruta Demo 101",
  "municipio": "Municipio de ejemplo",
  "descripcion": "Recorrido de ejemplo para conocer los espacios culturales locales.",
  "duracion_minutos": 60,
  "lugares": [1, 2]
}
```

Eventos, POST /api/eventos/ (elige una fecha futura real para tu ensayo):

```json
{
  "nombre": "Encuentro Demo 101",
  "descripcion": "Actividad cultural de ejemplo para compartir las historias locales.",
  "lugar": 1,
  "tradicion": null,
  "fecha_hora": "2030-01-20T18:00:00-05:00",
  "cupos_totales": 5,
  "precio": "25000.00"
}
```

Reservas, POST /api/reservas/:

```json
{
  "evento": 1,
  "cantidad": 2
}
```

No agregues usuario: lo decide el JWT. Ese evento debe ser futuro y tener cupos.

Resenas, POST /api/resenas/:

```json
{
  "reserva": 1,
  "calificacion": 5,
  "comentario": "Fue una experiencia cultural muy interesante."
}
```

Esa reserva debe ser tuya, activa y de un evento pasado. Para los detalles,
actualizaciones y bajas se usa la ruta del modulo seguida del ID y barra final,
por ejemplo /api/resenas/ID/. Las reglas del modulo siguen aplicando.

## 10. Login, permisos y PostgreSQL

El frontend manda usuario y clave a /api/token/. SimpleJWT verifica la cuenta
y entrega access y refresh. Cada consulta protegida envia access en el header
Authorization. Access dura 30 minutos; refresh, un dia, en esta configuracion.
El backend usa JWTAuthentication e IsAuthenticated como opciones por defecto.

Estar autenticado no implica poder hacer cualquier cosa. Las reservas privadas
se restringen a su propietario o administrador. Las resenas tienen controles
de autoria para editar/eliminar. No se implemento un sistema completo de roles
editor/turista para todos los catalogos: no afirmes que existe.

Tu conexion esta en .env: motor PostgreSQL, base turismo_cultural, usuario
turismo_app, host 127.0.0.1 y puerto 5433. No muestres la clave al presentar.
La base e2e se llama db_turismo_e2e y usa el mismo servidor PostgreSQL.

Para demostrar el motor realmente usado en una terminal:

```powershell
. .\scripts\entorno.ps1 -Base postgres
python manage.py shell -c "from django.db import connection; connection.ensure_connection(); print(connection.vendor, connection.settings_dict['NAME'])"
```

Debe imprimir postgresql y turismo_cultural. No basta con decir que psycopg2
esta instalado: eso no prueba cual base esta usando Django.

La prueba Django usa otra base temporal, `test_turismo_cultural`, que crea y
elimina durante el ensayo. No es la misma que el servidor de Cypress/Newman.

## 11. Que archivos contienen las pruebas

| Archivo | Que prueba |
| --- | --- |
| turismo/tests.py | API y reglas del CRUD de lugares |
| turismo/test_tradiciones.py | API y reglas de tradiciones |
| turismo/test_rutas.py | Rutas, lugares y orden de paradas |
| turismo/test_eventos.py | Eventos, fechas, cupos y relaciones |
| turismo/test_reservas.py | Reservas, permisos, cupos, cancelaciones y concurrencia |
| turismo/test_resenas.py | Resenas, autoria, reservas y validaciones |
| turismo/test_regresiones.py | Errores anteriores para comprobar que no reaparezcan |
| turismo/test_unitarias.py | 19 pruebas aisladas de servicios y normalizacion de texto |
| customers/tests.py | Pruebas del ejercicio anterior, incluidas en la suite completa |
| tests/sesion.test.cjs | 24 pruebas JavaScript de sesion, red y respuestas inesperadas |
| cypress/e2e/login.cy.js | Login incorrecto y correcto desde el navegador |
| cypress/e2e/reservas.cy.js | Reservar/cancelar y rechazar cantidades invalidas |
| cypress/e2e/resenas.cy.js | Publicar/editar/eliminar y rechazar comentario corto |
| cypress.config.js | Direccion base y configuracion de Cypress |
| postman/Turismo.newman.collection.json | Coleccion de 40 peticiones con 133 validaciones |
| k6/carga.js | Carga de lecturas y limites de aprobacion |
| k6/resultados/humo.json y carga.json | Evidencia de las ultimas ejecuciones guardadas de k6 |

En `API Django - practica/` hay peticiones YAML para Postman. La coleccion JSON
preparada para Newman es la de postman/Turismo.newman.collection.json.
En `thunder/` hay una coleccion y un entorno importables. Son archivos de
herramientas de pruebas, no el backend del CRUD.

## 12. Como ejecutar y explicar cada tipo de prueba

### A. Unitarias: una regla pequena y aislada

Una prueba unitaria comprueba una parte pequena. En `test_unitarias.py` se
simula el repositorio con mocks, sin conectarse a la base ni enviar HTTP.

Ejemplo real: se configura buscar_repetido para devolver True. Se llama a
crear, se espera un ValueError y se comprueba que el repositorio NO guarde.
Eso verifica una regla sin depender de PostgreSQL.

```powershell
. .\scripts\entorno.ps1 -Base postgres
python manage.py test turismo.test_unitarias --verbosity 2
```

`--verbosity 2` muestra los nombres de las pruebas. `assertEqual` comprueba
igualdad; `assertRaises` comprueba que se produzca el error esperado;
`assert_not_called` comprueba que no se llamo a una funcion simulada.

### B. API e integracion con Django

APITestCase permite enviar peticiones de prueba a las vistas Django y revisar
estado, respuesta y registros. Usa una base de pruebas, no la del avance.
No necesita que runserver este encendido. Es distinto de usar Thunder a mano.

```powershell
.\scripts\pruebas.ps1 -Base postgres
```

El script hace check, verifica que no falten migraciones, ejecuta toda la suite
de Django y luego las pruebas JavaScript. Ultima ejecucion documentada: 166
pruebas Django aprobadas, ninguna omitida, y 24 JavaScript aprobadas.

Las 166 mezclan unitarias y pruebas de API/integracion, e incluyen las del
ejercicio customers. Las 19 unitarias aisladas estan dentro de las 166;
no debes sumarlas para decir 185.

Para ejecutar solo el modulo de reservas:

```powershell
. .\scripts\entorno.ps1 -Base postgres
python manage.py test turismo.test_reservas --verbosity 2
```

### C. Reservas simultaneas

```powershell
. .\scripts\entorno.ps1 -Base postgres
python manage.py test turismo.test_reservas.ReservasSimultaneasTests --verbosity 2
```

La prueba crea 12 usuarios y un evento de cinco cupos. Una barrera sincroniza
los hilos antes de pedir un cupo por usuario. Comprueba cinco respuestas 201,
siete respuestas 400 y cinco reservas activas. Con PostgreSQL pasa; con SQLite
se omite porque no tiene el bloqueo de filas requerido por esa prueba.

Puedes decir: "Comprueba que solicitudes al mismo tiempo no vendan mas cupos
de los disponibles". Cubre creaciones, no todas las operaciones concurrentes.

### D. JavaScript con Node

```powershell
. .\scripts\entorno.ps1 -Base postgres
node --test tests/sesion.test.cjs
```

Estas 24 pruebas simulan elementos de la pantalla, almacenamiento y fetch.
Comprueban sesiones corruptas, tokens incompletos, fallos de red y respuestas
que no son JSON en los seis scripts. No abren un navegador real y no sustituyen
Cypress. Si npm esta disponible, `npm test` ejecuta estas mismas pruebas.

### E. Preparar Cypress, Newman y k6

Estos SI necesitan un servidor HTTP encendido. Para no usar tus datos normales:

Terminal 1:

```powershell
cd C:\Users\crist\OneDrive\Documentos\DjangoVideos
.\scripts\iniciar.ps1 -Base e2e -Puerto 8002
```

Terminal 2, en la misma carpeta, en TU equipo:

```powershell
. .\scripts\entorno.ps1 -Base e2e
$datos = Get-Content .revision\credenciales_e2e.json -Raw | ConvertFrom-Json
$env:CYPRESS_USUARIO = $datos.usuario
$env:CYPRESS_CLAVE = $datos.clave
```

Esto lee el usuario de pruebas local sin mostrar su clave. Ese archivo no
existe en otro clon: alli deben crear un usuario y definir las variables con
su propia cuenta, como explica el contexto para el equipo.

### F. Cypress: el navegador hace acciones

Desde la terminal 2 ya preparada:

```powershell
npx cypress run --config baseUrl=http://127.0.0.1:8002
```

Ejecuta los tres archivos y seis pruebas. Para verlo de forma interactiva:

```powershell
$env:CYPRESS_BASE_URL = 'http://127.0.0.1:8002'
npx cypress open
```

En Cypress selecciona pruebas E2E, un navegador disponible y uno de los archivos.
La interfaz puede variar con la version. En el codigo, `cy.visit` abre una
pagina, `cy.get` busca elementos, `type` escribe, `click` pulsa y `should`
comprueba un resultado. `cy.env` lee las credenciales sin escribirlas en el repo.

Las pruebas actuales cubren login, reservas y resenas; no todos los flujos de
los seis modulos. No necesitas instalar Selenium: el requisito admite Cypress.

### G. Postman y Newman: pruebas de API

```powershell
.\scripts\newman.ps1 -Url http://127.0.0.1:8002
```

Postman permite preparar peticiones; Newman ejecuta la coleccion en terminal.
La coleccion comprueba estados, respuestas y reglas de los modulos. La ultima
ejecucion documentada completo 40 peticiones y 133 validaciones sin fallos.

Una peticion puede tener varias validaciones: por eso 40 y 133 no son la misma
cantidad. `pm.test` define una comprobacion. `pm.expect` o las aserciones de
respuesta expresan que deberia ocurrir. Es una coleccion de pruebas de API;
no afirmes que se definio un contrato formal OpenAPI si no lo hay.

Thunder y Postman manuales sirven para mostrar la peticion. Newman aporta
ejecucion automatizada y resultados contables.

### H. k6: muchas consultas durante un tiempo

```powershell
.\scripts\rendimiento.ps1 -Perfil humo
.\scripts\rendimiento.ps1 -Perfil carga
```

Humo: 1 usuario virtual durante 10 segundos. Carga: aumenta hasta 10 usuarios
virtuales durante un minuto, consultando los seis modulos y esperando un segundo
por vuelta. Hace un login inicial y comparte su JWT para medir consultas.

No crea reservas durante la carga. La prueba de concurrencia de Django es la
que crea las 12 solicitudes simultaneas; no son la misma prueba.

Los limites son menos de 1 % de errores HTTP, todas las comprobaciones correctas
y p95 menor a 1000 ms en cada modulo. Si no se cumplen, k6 devuelve un error.
Los JSON de resultados no guardan el token ni las claves.

Ultima carga guardada: 1843 peticiones, cero errores HTTP, 3686 comprobaciones
aprobadas, promedio de 64.38 ms y p95 global de 158.16 ms. Esto significa que
aproximadamente el 95 % de las respuestas medidas quedo por debajo de ese tiempo.
Datos pequenos, un JWT compartido y lista de resenas vacia: no demuestra la
capacidad maxima ni el rendimiento de produccion.

`docs/PRUEBAS_RENDIMIENTO.md` explica el plan, entorno, ocho limites y analisis.
Ejecutar de nuevo reemplaza los archivos de resultados de ese perfil.

### I. SonarQube y cobertura

SonarQube revisa el codigo para detectar problemas de calidad y seguridad.
Cobertura indica que lineas o ramas del codigo fueron recorridas al ejecutar
pruebas; un porcentaje alto no garantiza que todas las reglas esten bien.

La cobertura de Python se midio: 97.19% de lineas y 96.43% de ramas, con 166
pruebas sobre PostgreSQL. SonarQube se ejecuto y quedo en Quality Gate OK; no
reporta bugs, vulnerabilidades ni code smells activos. La cobertura total que
muestra Sonar es 50.6% porque el frontend no genera cobertura de JavaScript/HTML.
Los detalles y limites estan en docs/SONAR_COBERTURA.md.

## 13. Un recorrido de presentacion de unos 10 minutos

1. Presentacion: "Rutas con Historia organiza lugares, tradiciones y actividades
   para dar a conocer la cultura local". Explica a que comunidad lo orientan,
   sin presentar los datos ficticios como investigacion real.
2. Abre la pantalla: indica los seis modulos del menu.
3. Haz el CRUD completo de un lugar: crear, ver, editar y desactivar.
4. Marca Ver inactivos para demostrar la baja logica.
5. En Thunder muestra login, GET, POST, PATCH y DELETE sobre un registro de ensayo.
6. Abre lugares_api.py, su serializer, service, repository y models.py; sigue
   una peticion usando el recorrido de la seccion 8.
7. Muestra reservas y explica cupos, total y autoria mediante JWT.
8. Ejecuta la suite de 166 pruebas en PostgreSQL o muestra la prueba de reservas
   simultaneas con verbosity 2.
9. Muestra Cypress o Newman y el resumen guardado de k6; distingue que mide cada uno.
10. Muestra el tablero local de SonarQube; el PDF APA lo prepara el equipo.

Si te piden demostrar un resultado actualizado, ejecuta la prueba. Si muestras
un JSON guardado, di que corresponde a la ejecucion y fecha que indica el archivo.
No cambies sus numeros a mano para que parezcan mejores.

## 14. Preguntas de la profesora con respuestas cortas

| Pregunta | Respuesta que puedes desarrollar |
| --- | --- |
| Cuantos CRUD tienen | Seis: lugares, tradiciones, rutas, eventos, reservas y resenas |
| Donde esta el CRUD | La API del modulo recibe las operaciones; serializer valida, service aplica reglas y repository guarda |
| Donde esta el frontend | templates/turismo tiene HTML y static/turismo tiene JavaScript y CSS |
| Que hace Django REST | Ayuda a recibir peticiones, validar/serializar datos y responder como API |
| Que base utilizan | PostgreSQL, configurado por .env; SQLite queda como alternativa |
| Que es JWT | Token firmado que se envia en Authorization para autenticar cada peticion |
| Que diferencia hay entre access y refresh | Access autoriza consultas; refresh permite obtener otro access cuando corresponde |
| Que pasa al borrar | Se cambia activo a False; en reservas se cancela y se liberan cupos para eventos futuros |
| Donde esta la regex | En los campos nombre y municipio de models.py mediante RegexValidator |
| Que regla de negocio tienen | Reservar sin superar cupos; tambien hay reglas de municipio y resenas |
| Por que 166 no significa 166 unitarias aisladas | La suite mezcla pruebas unitarias y de API/integracion |
| Para que sirve Cypress | Prueba acciones visibles de la aplicacion en un navegador |
| Para que sirve Newman | Ejecuta automaticamente las peticiones y validaciones de la coleccion |
| Para que sirve k6 | Mide respuestas y errores bajo una carga definida |
| Que falta | El equipo debe revisar los avisos de Newman, comprobar la integracion final de ramas y preparar su PDF APA |

No tienes que recitar la frase exacta. Intenta describir la accion que acabas
de hacer y abre el archivo correspondiente para apoyarte.

## 15. Problemas habituales y que hacer

| Situacion | Que revisar |
| --- | --- |
| No abre 8001 | Que Django siga ejecutandose y que hayas usado la URL y puerto correctos |
| Puerto ocupado | Si ya esta tu proyecto usalo; no cierres el otro Django de 8000 |
| No se puede conectar a PostgreSQL | Iniciar scripts/iniciar_postgres.ps1 y revisar la conexion local sin mostrar la clave |
| No existe una tabla | Elegir la base correcta en esa terminal y ejecutar python manage.py migrate |
| La clave no funciona en e2e | Esa base tiene usuarios diferentes; no copia automaticamente los de turismo_cultural |
| Thunder devuelve 401 | Obtener access nuevo y ponerlo en Auth Bearer de ESA peticion |
| Devuelve 400 | Leer el mensaje: campo invalido, nombre repetido, fecha, cupos u otra regla |
| DELETE devuelve 204 vacio | Es correcto, no tiene cuerpo de respuesta |
| No puedo resenar el evento | Debe ser pasado y tener tu reserva activa; preparar cargar_resenas_demo si hace falta |
| No aparece una resena | Cypress/Newman eliminan las que crean al terminar sus flujos correctos |
| Cypress dice que no llega al servidor | Servidor e2e en 8002 y baseUrl apuntando a 8002 |
| npx o npm no se reconocen aqui | Cargar entorno.ps1; en otro equipo instalar Node/npm |
| Un ejemplo de evento ya paso | Crear otro futuro; los ejemplos no mantienen eternamente las fechas vigentes |

Si algo falla, mira el mensaje y la terminal antes de editar codigo. Una
peticion rechazada por datos invalidos puede ser el comportamiento correcto.

## 16. Tu rama y como compartir el proyecto

Tus cambios van en `cristian-serrano`. Revisa `git branch --show-current` antes
de trabajar. `git status` muestra cambios locales; `git add` prepara archivos;
`git commit` guarda el cambio y `git push origin cristian-serrano` lo sube a tu rama.

Subir tu rama no la integra automaticamente en main. Para eso hay un Pull Request
con base main y compare cristian-serrano. El proyecto final debe conservar evidencia
de los aportes de cada integrante, no hacer todos los commits bajo la misma cuenta.

No subas .env, credenciales, tokens, bases, .venv ni node_modules. Las instalaciones
se repiten con requirements.txt, package-lock.json y la configuracion de cada PC.
Los documentos tecnicos de esta carpeta sirven para entender y reproducir el
avance; el PDF final lo redacta el equipo segun la consigna de la profesora.

## 17. Lista corta para antes de la clase

- Ubica tu carpeta y confirma la rama cristian-serrano.
- Enciende PostgreSQL y Django y comprueba que abre 8001.
- Comprueba tu login antes de presentar.
- Abre VS Code con lugares_api.py, lugares_serializer.py, lugares_service.py,
  lugares_repository.py, models.py, inicio.html y lugares.js.
- Prepara Thunder con una peticion de login y una GET con token vigente.
- Practica un nombre de lugar nuevo para evitar duplicados.
- Ten listas las terminales de pruebas y el servidor e2e si los vas a usar.
- Recuerda: seis CRUD; borrado logico; 166 es la suite de Django, no solo unitarias.
- Explica las limitaciones y pendientes con lo que realmente se ejecuto.
