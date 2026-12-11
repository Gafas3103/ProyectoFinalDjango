# Como presentar el avance con Thunder Client

Equipo: Cristian Serrano, Alejandro Rivera y Palencia Florez.

## 1. Preparar el proyecto

Abre PowerShell en DjangoVideos y ejecuta:

```powershell
cd "C:\Users\crist\OneDrive\Documentos\DjangoVideos"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 8001
```

Deja esa terminal abierta. Si el puerto esta ocupado por este mismo proyecto,
usa el servidor que ya esta abierto. Para cargar las correcciones, reinicia
solamente este servidor con Ctrl+C y el ultimo comando. Tu otro proyecto usa 8000.

Abre http://127.0.0.1:8001/ y http://127.0.0.1:8001/tradiciones/.
Usa tu usuario de Django. Si aun no tienes uno:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

## 2. Abrir Thunder Client

1. Abre VS Code y la carpeta DjangoVideos.
2. Pulsa el icono de Thunder Client, con forma de rayo, en la barra lateral.
3. Pulsa New Request. Se abre una peticion con GET seleccionado.
4. El metodo es el selector GET/POST/etc. La URL es el campo de la direccion.
5. Body contiene los datos que envias. Response contiene los que devuelve Django.
6. Send envia la peticion. El codigo de estado aparece en la respuesta.

Si la extension no aparece, instalala desde Extensions buscando Thunder Client,
autor Ranga Vadhineni, o ejecuta `code --install-extension rangav.vscode-thunder-client`.
Si tu version solicita iniciar sesion en Thunder Client, completa ese paso tu mismo.

## 3. Primera peticion: iniciar sesion

Metodo: POST.

URL:

```text
http://127.0.0.1:8001/api/token/
```

En Auth elige None. En Body elige JSON y escribe tus datos reales:

```json
{
  "username": "TU_USUARIO",
  "password": "TU_CLAVE"
}
```

Pulsa Send. Debe devolver 200 con `access` y `refresh`.
En la respuesta copia SOLO el contenido de access, sin comillas.
Es el token corto que vas a usar en las demas peticiones; no es tu contrasena.
No guardes el token ni la clave en archivos que vayas a subir a GitHub.

Lo que puedes explicar: "Django comprueba las credenciales y SimpleJWT entrega
un token de acceso. No estoy creando un usuario, estoy iniciando sesion".

## 4. Poner el token en cada peticion protegida

Crea otra New Request. En Auth elige Bearer y pega el access en el campo del token.
No escribas la palabra Bearer dentro de ese campo: Thunder la agrega.
Repite esa configuracion al crear cada peticion nueva.

La alternativa equivalente es agregar en Headers:

```text
Authorization: Bearer PEGA_AQUI_EL_ACCESS
```

Usa una sola de las dos formas. Si devuelve 401, revisa el token o inicia sesion de nuevo.
El access dura 30 minutos y refresh un dia en la configuracion actual.

## 5. Crear un lugar

POST `http://127.0.0.1:8001/api/lugares/`

Auth: Bearer. Body: JSON.

```json
{
  "nombre": "Lugar Demo Ensayo1",
  "municipio": "Municipio de ejemplo",
  "direccion": "Calle 1",
  "descripcion": "Lugar ficticio creado para demostrar el avance de turismo cultural."
}
```

Respuesta: 201 Created. Anota el `id` que devuelve. Ese es tu LUGAR_ID.
No supongas que sera 1. En las URLs siguientes reemplaza LUGAR_ID por ese numero.
Si repites el nombre en el mismo municipio, devuelve 400; para otro ensayo cambia
Ensayo1 por Ensayo2. Los inactivos tambien cuentan como duplicados.

Di: "POST crea el lugar. El serializer revisa los campos y el servicio verifica duplicados".

## 6. Consultar y actualizar el lugar

GET `http://127.0.0.1:8001/api/lugares/` lista los activos: 200.

GET `http://127.0.0.1:8001/api/lugares/LUGAR_ID/` consulta uno: 200.

Para cambiar solo la direccion:

PATCH `http://127.0.0.1:8001/api/lugares/LUGAR_ID/`

```json
{"direccion": "Calle 2"}
```

Debe responder 200 con la nueva direccion. Haz GET otra vez para comprobarlo.
Para mostrar PUT usa la misma URL, envia todos los campos obligatorios del POST
y cambia la direccion. PUT es actualizacion completa; PATCH permite cambios parciales.
En GET no necesitas Body.

## 7. Crear una tradicion asociada

POST `http://127.0.0.1:8001/api/tradiciones/`

Auth: Bearer. Body: JSON. En lugar coloca el ID real del lugar creado:

```json
{
  "nombre": "Tradicion Demo Ensayo1",
  "municipio": "Municipio de ejemplo",
  "tipo": "artesania",
  "epoca": "Todo el año",
  "descripcion": "Encuentro ficticio para compartir saberes y tradiciones de la comunidad.",
  "lugar": 1
}
```

El 1 es solo un ejemplo: cambialo por tu LUGAR_ID. Respuesta esperada: 201.
Anota el id nuevo como TRADICION_ID. No es el mismo ID que el del lugar.
La respuesta tambien incluye lugar_nombre y tipo_nombre, que son de solo lectura.
Los tipos aceptados son danza, gastronomia, artesania, celebracion y relato.
Si no deseas asociar un lugar, envia `"lugar": null`.

## 8. Consultar y actualizar la tradicion

GET `http://127.0.0.1:8001/api/tradiciones/` lista las activas.

GET `http://127.0.0.1:8001/api/tradiciones/TRADICION_ID/` muestra el detalle.

PATCH en esa ultima URL, con este Body JSON, cambia la epoca:

```json
{"epoca": "Diciembre"}
```

Las tres operaciones responden 200 cuando los datos son validos.

## 9. Mostrar validaciones: los errores esperados tambien son pruebas

- Quita el token en una peticion GET de lugares: 401. Vuelve a ponerlo despues.
- Repite exactamente el POST del lugar: 400 por duplicado.
- Prueba un POST con municipio "Pueblo123": 400 por la expresion regular.
- Con la tradicion ya asociada, intenta este PATCH al LUGAR_ID:

```json
{"municipio": "Otro municipio"}
```

Debe devolver 400 y conservar el municipio original.
Explica: "Evito que el lugar cambie de municipio dejando incoherente su tradicion".
Un 400 por datos invalidos es una respuesta esperada, no una caida del sistema.

## 10. Mostrar borrado logico

Primero DELETE `http://127.0.0.1:8001/api/tradiciones/TRADICION_ID/`.
Auth Bearer, sin Body. Devuelve 204 No Content: la respuesta vacia es correcta.

Luego GET en la misma URL: responde 200 con `"activo": false`.
La tradicion existe, pero no aparece en el listado normal.

Despues DELETE `http://127.0.0.1:8001/api/lugares/LUGAR_ID/`: 204.
Haz GET en esa misma URL: 200 con `"activo": false`.

Para listar tambien los desactivados:

```text
GET http://127.0.0.1:8001/api/lugares/?incluir_inactivos=1
GET http://127.0.0.1:8001/api/tradiciones/?incluir_inactivas=1
```

No se permite editar un registro inactivo. DELETE es borrar logico en esta API.

## 11. Renovar el token, si te lo preguntan

POST `http://127.0.0.1:8001/api/token/refresh/`, Auth None, Body JSON:

```json
{"refresh": "PEGA_AQUI_EL_REFRESH"}
```

Responde 200 con un access nuevo. Usalo en Auth Bearer de las siguientes peticiones.

## Coleccion preparada, opcional

Puedes importar `thunder/Turismo.postman_collection.json` desde Collections,
menu de la seccion, Import. Es formato Postman 2.1 compatible con Thunder.
La coleccion correcta se llama "Turismo - presentacion".
No contiene contrasenas, tokens ni scripts que necesites entender de antemano.

Para el entorno, cambia a la pestana Env y usa su menu > Import.
Selecciona `thunder/Turismo.postman_environment.json`.
En Env abre "Turismo local", completa sus valores y activa ese entorno.
Las URLs y cuerpos usan variables. Configura en ese entorno local de Thunder:
base_url=http://127.0.0.1:8001, usuario, clave, token, refresh, lugar_id,
tradicion_id, ruta_id, evento_id, reserva_id y ensayo=Ensayo1. Actualiza token/refresh tras el login y los ID tras crear.
Activa el entorno antes de enviar peticiones.
En tu equipo ya estan importadas la coleccion "Turismo - presentacion" y el entorno
"Turismo local". La peticion 02 se comprobo en Thunder y responde 401 sin token,
que es lo esperado. Las credenciales estan vacias: completalas solo en tu entorno local.
Si tu version pide una licencia para importar, usa el procedimiento manual de arriba.
Crear y entender las peticiones manualmente es suficiente para esta demostracion.

## Como explicar la construccion

"El avance tiene dos modulos: lugares y tradiciones. La pantalla esta hecha con
HTML, JavaScript y Bootstrap. JavaScript envia peticiones a una API con Django REST.
La API usa modelos, serializers, servicios y repositorios, siguiendo la estructura
estudiada en los videos. Para el acceso usamos SimpleJWT".

Recorrido de una peticion:

```text
Thunder o pantalla -> URL -> API -> serializer -> servicio -> repositorio -> modelo/base
```

En las consultas GET no siempre interviene la validacion del serializer de entrada;
el serializer de salida convierte los modelos a JSON.

| Archivo o concepto | Explicacion sencilla |
| --- | --- |
| config/urls.py | Asocia una direccion con una clase de la API |
| turismo/models.py | Define LugarCultural y Tradicion, sus campos y la relacion |
| ForeignKey | Una tradicion puede apuntar a un lugar; muchas pueden usar el mismo |
| serializer | Valida campos y convierte entre datos JSON y objetos de Python |
| service | Reglas: duplicados, municipio y registros inactivos |
| repository | Consultas con el ORM de Django, sin escribir SQL manual |
| APIView | Clase donde get/post/put/patch/delete atienden los metodos HTTP |
| __init__ | Constructor que prepara el repositorio del servicio |
| self | La instancia actual de la clase |
| regex | Patron que controla los caracteres permitidos |
| activo | Campo booleano del borrado logico |
| JWT | Token de acceso; SimpleJWT lo genera y Django lo verifica |
| migracion | Archivo que crea o cambia las tablas; se aplica con migrate |

## Que mostrar del codigo, en orden

1. models.py: campos, ForeignKey y activo.
2. config/urls.py: /api/lugares/ y /api/tradiciones/.
3. lugares_api.py: POST valida con serializer.is_valid y llama al servicio.
4. lugares_service.py: validaciones de duplicados y municipio.
5. lugares_repository.py: crear con objects.create; desactivar guarda activo=False.
6. templates y static: formulario HTML y fetch que llama a la API.
7. test_regresiones.py: un caso que reproducia un bug y ahora pasa.

## Preguntas habituales

- Que diferencia hay entre POST y PUT: POST crea; PUT actualiza un registro existente.
- Por que PATCH: cambia algunos campos sin reenviar los demas obligatorios.
- Por que 204: se desactivo correctamente y no se devuelve un cuerpo.
- Por que 401: falta el token o no es valido.
- Por que 400: la peticion llega, pero sus datos no cumplen una validacion.
- Por que 404: el ID solicitado no existe.
- Que validaciones hay: regex de nombre/municipio, descripcion minima de 20 y maxima
  de 2000, tipos de tradicion permitidos, duplicados y municipio del lugar.
- Donde se validan: algunas en el serializer/modelo; las reglas del negocio en el servicio.
- Se borra la informacion: no, se cambia activo a false y se oculta del listado normal.
- Que base usa este avance: PostgreSQL local si se inicia con `scripts/iniciar.ps1`; SQLite sigue disponible como alternativa.
- Hay seis CRUD de turismo: lugares, tradiciones, rutas, eventos, reservas y resenas. Cypress, Newman, k6, PostgreSQL y SonarQube tienen resultados documentados. El PDF APA del equipo sigue pendiente.
- Que pruebas hay: la ultima suite documentada tiene 166 pruebas Django aprobadas y 24 pruebas JavaScript. Las del
  backend mezclan pruebas de API y reglas del servicio; no son todas unitarias aisladas.
- Se puede borrar desde el administrador: la opcion de eliminar esta bloqueada para
  lugares y tradiciones. Las desactivaciones se demuestran desde la API o la pantalla.

En otra terminal puedes mostrar:

```powershell
.\.venv\Scripts\python.exe manage.py test
node --test tests/sesion.test.cjs
```

Repasa los archivos y realiza un ensayo completo. Explica el proceso real y lo que
puedes demostrar; adapta estas explicaciones a tus palabras.

## Si algo falla durante la presentacion

- Connection refused: revisa la terminal de Django y el puerto 8001.
- 404: revisa la URL, el ID real y la barra final /.
- 401: genera un access nuevo y pegalo sin comillas en Auth Bearer.
- 400: lee el mensaje de la respuesta y revisa el Body.
- 405: ese metodo no existe para esa URL; POST va en la lista y PUT/PATCH/DELETE en /ID/.
- 500: mira el error en la terminal; no cambies datos al azar.
- Puerto ocupado: no detengas tu otro proyecto del puerto 8000.

Referencias oficiales:
- https://docs.thunderclient.com/protocols/http
- https://docs.thunderclient.com/features/import
- https://marketplace.visualstudio.com/items?itemName=rangav.vscode-thunder-client
