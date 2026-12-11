> **Documento historico de un avance inicial.** Su estado de dos CRUD ya no aplica. Para el estado vigente revisa `docs/CONTEXTO_PARA_TERMINAR.md` y `docs/GUIA_DESDE_CERO.md`.

# Rutas con Historia: contexto para continuar el proyecto

Guia para Cristian Serrano, Alejandro Rivera y Palencia Florez.
Estado revisado el 3 de diciembre de 2026. Sirve para una persona que empieza desde
cero y como contexto tecnico para un asistente, si su uso esta autorizado en la clase.

## 1. Que estamos haciendo

Una aplicacion web de turismo cultural para consultar y administrar lugares,
tradiciones, rutas, eventos, reservas y resenas de una comunidad.
No hay un municipio definitivo documentado en este avance; confirmenlo con el equipo. Los registros que
dicen "ejemplo" son ficticios: no representan una investigacion ya realizada.

El objetivo es reunir informacion cultural y permitir participar en actividades.
No es solamente una pagina informativa: debe tener operaciones REST, usuarios,
reglas del negocio y pruebas.

## 2. Requisitos del proyecto final

- Equipo de 3 a 4 integrantes; actualmente hay tres nombres.
- Frontend con una tecnologia permitida y un framework de estilos.
- Backend con Django REST Framework y Python.
- Minimo seis CRUD completos, con borrado logico, mas login.
- Autenticacion JWT.
- Reglas de negocio y validaciones con expresiones regulares.
- Base de datos PostgreSQL.
- Repositorio GitHub, una rama por integrante y aportes reales de cada uno.
- Minimo 12 pruebas unitarias del backend.
- Pruebas funcionales con Selenium o Cypress.
- Coleccion de pruebas de API/contrato con Postman.
- Pruebas de rendimiento con JMeter, k6 o Gatling.
- Analisis con SonarQube.
- Documentar resultados, problemas encontrados, correcciones y limitaciones.
- Documento PDF con planteamiento, descripcion, justificacion, objetivos,
  Gantt, presupuesto, Scrum y plan de pruebas, con formato APA 7.

El enunciado tambien exige similitud menor al 21% y restringe el uso de IA.
Confirmen con la profesora que apoyo permite. Esta guia no cambia esas condiciones.
Las fechas vigentes de entrega deben confirmarse con ella.

## 3. Estado real: que existe y que no

| Parte | Estado |
| --- | --- |
| Login y renovacion JWT | Implementados con SimpleJWT |
| Lugares culturales | CRUD, pantalla, validaciones y borrado logico |
| Tradiciones locales | CRUD, pantalla, tipo de tradicion y lugar opcional |
| Navegacion entre ambos modulos | Implementada, con la misma sesion |
| Datos de demostracion | Comandos para generar ejemplos ficticios |
| Clientes y tipos de documento | Practica anterior de los videos; no son los modulos del turismo |
| Rutas culturales | Pendiente |
| Eventos | Pendiente |
| Reservas | Pendiente |
| Resenas | Pendiente |
| PostgreSQL | Configuracion prevista, conexion y validacion pendientes |
| Pruebas del backend | Ultima revision registrada: 43 aprobadas |
| Pruebas de JavaScript | Ultima revision registrada: 8 aprobadas |
| Pruebas funcionales automatizadas | Pendientes |
| Postman y Thunder Client | Peticiones preparadas; ampliar para los modulos nuevos |
| Rendimiento y SonarQube | Pendientes |
| Documento academico final | Pendiente de completar por el equipo |

Tenemos **2 de los 6 CRUD del turismo**, no el proyecto completo.
Las 43 pruebas del backend mezclan pruebas de API y reglas del servicio. No todas
son unitarias aisladas: hay que asegurar que se cumpla ese requisito especifico.
Las ocho pruebas de JavaScript no sustituyen las doce unitarias de backend.

## 4. Repositorio y rama de partida

Repositorio: https://github.com/Gafas3103/ProyectoFinalDjango

La base local revisada es el commit `69f5f02`, "Corrige validaciones y sesiones",
en la rama `cristian-serrano`. La referencia local `origin/cristian-serrano` coincide.
La referencia local `origin/main` todavia apunta a `8a081b9`, la practica inicial.
Estas referencias pueden cambiar cuando el equipo publique nuevos avances.

Por eso, para recibir el avance descrito aqui, clonen la rama `cristian-serrano`.
Antes de integrar trabajos nuevos, Cristian debe proponer el avance de esa rama
hacia `main` mediante un pull request, revisarlo y acordar su integracion.
No se ha realizado ese merge como parte de esta guia.

Si el repositorio es privado, su propietario debe dar acceso a los companeros.
Cada persona debe trabajar con su propia cuenta de GitHub.

## 5. Instalacion desde cero en Windows

Necesitan Git, Python, VS Code y un navegador. Para ejecutar las pruebas de
JavaScript tambien necesitan Node.js con soporte de `node --test`.
La version de Python usada en este equipo es 3.13.17.
Las dependencias de Python estan declaradas en `requirements.txt`.

En PowerShell comprueben:

```powershell
git --version
python --version
node --version
```

Desde la carpeta donde quieran guardar el proyecto:

```powershell
git clone --branch cristian-serrano https://github.com/Gafas3103/ProyectoFinalDjango.git
cd ProyectoFinalDjango
```

Creen UNA rama personal, segun corresponda:

```powershell
git switch -c alejandro-rivera
```

O, para el otro integrante:

```powershell
git switch -c palencia-florez
```

Configuren sus datos reales de autor para este repositorio:

```powershell
$nombreGit = Read-Host "Tu nombre"
$correoGit = Read-Host "Correo de tu cuenta de GitHub"
git config user.name "$nombreGit"
git config user.email "$correoGit"
```

Preparen el entorno, sin cambiar la politica de ejecucion de PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py cargar_lugares_demo
.\.venv\Scripts\python.exe manage.py cargar_tradiciones_demo
.\.venv\Scripts\python.exe manage.py runserver 8001
```

La contrasena de createsuperuser no muestra caracteres al escribir: es normal.
Cada computador crea sus propios usuarios y registros. La base local no se sube a Git.
Los comandos de ejemplos no duplican los mismos registros al repetirlos.

Abrir:

- http://127.0.0.1:8001/ para lugares.
- http://127.0.0.1:8001/tradiciones/ para tradiciones.
- http://127.0.0.1:8001/admin/ para el administrador de Django.

La terminal del servidor debe seguir abierta. Si ya tienen otro Django en 8000,
pueden mantenerlo funcionando. No detengan procesos de otros proyectos.

## 6. Tecnologias y palabras basicas

| Elemento | Que significa en este proyecto |
| --- | --- |
| Frontend | Pantallas HTML y codigo JavaScript que usa la persona |
| Bootstrap | Framework de estilos; su CSS esta guardado localmente |
| Backend | Django recibe peticiones, comprueba reglas y consulta la base |
| API REST | Direcciones y metodos HTTP para trabajar con los registros |
| JSON | Formato de los datos enviados y recibidos |
| CRUD | Crear, consultar, actualizar y desactivar |
| JWT | Token temporal para acceder a la API despues del login |
| ORM | Consultas a la base mediante objetos de Django |
| Migracion | Archivo que describe un cambio de las tablas |
| Commit | Version guardada del codigo en Git |
| Rama | Linea de trabajo separada para hacer cambios |
| Pull request | Propuesta para revisar e integrar una rama en otra |

No hay React, Angular, Docker ni un servidor frontend separado. No hace falta
crear otro proyecto web para continuar: Django sirve los templates y archivos static.
Bootstrap 5.3.8 esta incluido en `turismo/static/turismo/vendor/`, con su licencia.
La configuracion actual es de desarrollo local, con DEBUG activado.

## 7. Como funciona una peticion

```text
Pantalla o Thunder/Postman
    -> config/urls.py
    -> APIView
    -> serializer de entrada, si se reciben datos
    -> servicio
    -> repositorio
    -> modelo / base de datos
    -> serializer de salida
    -> respuesta JSON
```

Ejemplo: al guardar un lugar, JavaScript hace POST a `/api/lugares/`.
Django verifica el JWT. El serializer valida los campos. El servicio comprueba
que no exista el mismo lugar en el municipio. El repositorio guarda con el ORM.
La API devuelve el registro nuevo y el estado 201.

En un GET no se valida un formulario de entrada: se consultan los registros y
el serializer de salida los convierte en datos que pueden devolverse como JSON.

## 8. Donde esta cada cosa

```text
config/
  settings.py          configuracion, base de datos, JWT
  urls.py              direcciones de paginas y API
turismo/
  models.py            LugarCultural y Tradicion
  views.py             sirve las pantallas HTML
  admin.py             administrador; borrado fisico bloqueado
  textos.py            comparacion de nombres y municipios
  api/                 recibe GET, POST, PUT, PATCH, DELETE
  serializers/         campos, validaciones y salida JSON
  service/             reglas de negocio
  repository/          consultas y guardado
  migrations/          cambios de tablas que se deben compartir
  templates/turismo/   base.html, inicio.html y tradiciones.html
  static/turismo/      lugares.js, tradiciones.js, estilos.css
  management/commands/ datos de ejemplo
  tests.py             pruebas de lugares
  test_tradiciones.py  pruebas de tradiciones
  test_regresiones.py  pruebas de bugs corregidos
customers/             practica anterior de clientes
tests/sesion.test.cjs   pruebas de JavaScript
thunder/               coleccion y entorno sin credenciales
API Django - practica/ peticiones de Postman en formato YAML
postman/               plantilla de configuracion de Postman
docs/                  guias del avance y de la demostracion
```

`models.py` y los serializers definen datos y validaciones de campos.
Los servicios concentran las reglas; no las dejen solamente en JavaScript,
porque Thunder puede llamar a la API sin pasar por la pantalla.

## 9. Datos y reglas ya implementados

### Lugares

Campos: id, nombre, municipio, direccion opcional, descripcion y activo.

- Nombre y municipio tienen validaciones con expresiones regulares.
- La descripcion debe tener entre 20 y 2000 caracteres.
- No se admite repetir nombre y municipio, incluyendo registros inactivos.
- La comparacion de duplicados contempla mayusculas, tildes y espacios repetidos.
  Se conserva la diferencia entre una letra con tilde y una sin tilde.
- No se permite editar un lugar inactivo.
- No se puede cambiar su municipio si tiene tradiciones asociadas, incluso inactivas.
- Cambiar solo mayusculas del municipio no se considera cambiar de municipio.

### Tradiciones

Campos: id, nombre, municipio, tipo, epoca opcional, descripcion, lugar opcional y activo.
Tipos: `danza`, `gastronomia`, `artesania`, `celebracion` y `relato`.

- Mismas reglas de nombre, municipio, descripcion, duplicados y estado.
- Una tradicion puede no tener lugar: `lugar: null`.
- Si se asocia un lugar nuevo, debe estar activo y pertenecer al mismo municipio.
- Si el lugar se desactiva despues, se conserva el vinculo historico anterior.
  Se puede editar la informacion de la tradicion o quitar el vinculo.
- La respuesta incluye lugar_nombre y tipo_nombre, calculados para mostrar al usuario.

### Borrado logico

DELETE cambia `activo` a false. No llama a delete() sobre el registro.
El listado normal oculta los inactivos; la consulta por ID permite verlos.
El campo activo es de solo lectura en el serializer: para desactivar se usa DELETE.
El administrador tampoco permite borrar fisicamente estos dos modelos.

## 10. Login y direcciones de la API

Todas las direcciones de abajo usan `http://127.0.0.1:8001` al comienzo.
Usen siempre la barra final `/`.

| Ruta | Metodos y finalidad |
| --- | --- |
| `/api/token/` | POST: iniciar sesion con username y password |
| `/api/token/refresh/` | POST: renovar access usando refresh |
| `/api/lugares/` | GET: listar activos; POST: crear |
| `/api/lugares/ID/` | GET, PUT, PATCH, DELETE |
| `/api/lugares/?incluir_inactivos=1` | GET: incluir inactivos |
| `/api/tradiciones/` | GET: listar activas; POST: crear |
| `/api/tradiciones/ID/` | GET, PUT, PATCH, DELETE |
| `/api/tradiciones/?incluir_inactivas=1` | GET: incluir inactivas |

ID se reemplaza por el numero real devuelto al crear. Un lugar y una tradicion
pueden tener ID distintos. PUT recibe los campos obligatorios completos; PATCH
permite actualizar algunos. GET y DELETE no necesitan Body en esta API.

El login devuelve access y refresh. Las operaciones de turismo requieren:

```text
Authorization: Bearer TU_ACCESS
```

Access dura 30 minutos y refresh un dia en settings.py. La interfaz guarda los
tokens en sessionStorage de la pestana e intenta renovar el access si recibe 401.
No hay registro publico de usuarios ni perfiles de administrador/visitante implementados.
Actualmente cualquier usuario autenticado puede usar los CRUD de turismo.

Codigos: 200 correcto, 201 creado, 204 desactivado sin cuerpo, 400 datos o regla
invalidos, 401 falta autenticacion, 403 accion prohibida, 404 ID inexistente,
405 metodo incorrecto para la direccion. Un 400 esperado tambien puede ser evidencia de prueba.

En Thunder Client, importar la coleccion desde Collections > menu > Import y el
entorno desde Env > menu > Import. Archivos en `thunder/`.
Completar usuario, clave, token y los ID solo en el entorno local.
La guia `docs/DEMO_THUNDER.md` explica manualmente cada peticion y contiene los JSON.
Para Postman local, seguir `postman/LEEME.txt` y copiar la plantilla de configuracion.
Nunca usar la contrasena o el token de otro integrante.

## 11. Los cuatro modulos que faltan

Lo siguiente es una propuesta de diseno, NO codigo existente. Acordar campos y
nombres antes de programar. Mantener cada modulo como un avance separado.

### A. Rutas culturales

Agrupan varios lugares para un recorrido. Propuesta: nombre, municipio,
descripcion, duracion en minutos, lugares relacionados y activo.
Si el recorrido necesita un orden, agregar una relacion intermedia con el numero
de parada. Esa relacion no sustituye uno de los seis CRUD principales.

Reglas: al menos un lugar, lugares activos al crear/asociar, municipio coherente
y duracion positiva. Definir como conservar las asociaciones cuando un lugar se desactive.
Pantalla: formulario, seleccion de lugares, listado, detalle, editar y desactivar.

### B. Eventos culturales

Propuesta: nombre, lugar, fecha y hora, cupos totales, precio y activo.
Pueden relacionarse con una tradicion si el equipo lo necesita.

Reglas: lugar activo al programar, fecha futura para eventos nuevos, cupos
positivos y precio no negativo. No reducir cupos por debajo de las reservas confirmadas.
Definir que ocurre al cancelar un evento con reservas; no ocultarlo sin resolverlas.
Usar las fechas con zona horaria de Django, no comparaciones de texto.

### C. Reservas

Propuesta: evento, usuario, cantidad de cupos, estado, fecha de creacion y activo.
El usuario se toma de request.user; no aceptar que el cliente elija otro usuario arbitrario.

Reglas: evento vigente y activo, cantidad positiva y cupos suficientes.
Cancelar conserva el registro y libera sus cupos una sola vez. Repetir DELETE
no debe aumentar los cupos nuevamente.
La capacidad debe protegerse en el backend y probarse con solicitudes simultaneas.
Una opcion es usar transaction.atomic y bloqueo de la fila del evento en PostgreSQL.
No basta con comprobar cupos solo en la pantalla.

### D. Resenas

Propuesta: usuario, evento, calificacion de 1 a 5, comentario y activo.
La regla propuesta es que solo pueda opinar quien tenga una reserva confirmada
de un evento ya realizado. Una resena por usuario y evento.

Tomar el autor de request.user, validar la calificacion, evitar duplicados y
conservar las resenas desactivadas. Definir quien puede editar/desactivar cada resena.

## 12. PostgreSQL: pendiente obligatorio

La configuracion actual usa SQLite si no existe `DB_ENGINE=postgresql`.
No entregar el proyecto final suponiendo que SQLite cumple el requisito.

Ruta sugerida para preparar PostgreSQL:

1. Instalar PostgreSQL y comprobar el servicio.
2. Crear una base propia, por ejemplo `db_turismo`, desde pgAdmin.
3. En esa base, usando el usuario que sera propietario, ejecutar:

```sql
CREATE SCHEMA IF NOT EXISTS api_rest;
```

4. Configurar variables en la terminal desde la que se ejecutara Django:

```powershell
$env:DB_ENGINE = 'postgresql'
$env:DB_NAME = 'db_turismo'
$env:DB_USER = 'postgres'
$env:DB_HOST = 'localhost'
$env:DB_PORT = '5432'
$clavePostgres = Read-Host 'Clave de PostgreSQL' -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new('', $clavePostgres).Password
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver 8001
```

Usen sus propios valores. El nombre por defecto antiguo en settings.py es
db_customers; DB_NAME lo reemplaza sin cambiar el codigo.
El search_path configurado es api_rest,public.
Estas variables duran en esa terminal; el proyecto NO carga automaticamente un archivo .env.

SQLite y PostgreSQL son bases separadas. Cambiar de motor no copia usuarios ni datos.
Despues deben ejecutar las pruebas y documentar que se uso PostgreSQL realmente.
Para crear una base de pruebas, un usuario PostgreSQL restringido necesita los
permisos correspondientes; usar un entorno de desarrollo preparado para pruebas.

## 13. Pruebas que deben completar

Ejecutar las existentes antes y despues de modificar codigo:

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
node --test tests/sesion.test.cjs
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

Node.js no es necesario para ejecutar Django; se usa para las pruebas de JavaScript.
La ultima revision registro 43 pruebas Django y 8 JavaScript aprobadas. Cada nuevo
modulo debe agregar pruebas utiles; el conteo cambiara.

Pendientes de pruebas:

- Asegurar minimo 12 unitarias aisladas de backend, especialmente servicios y calculos.
- Pruebas API de los nuevos CRUD: permisos, entradas invalidas, reglas y baja logica.
- Selenium o Cypress: login, formularios, editar, desactivar y mensajes de error.
- Ampliar Postman y comprobar contratos: campos, tipos, estados y errores esperados.
- k6, JMeter o Gatling: definir carga y medir tiempos, errores y capacidad.
- Prueba de reservas simultaneas en PostgreSQL para evitar sobrecupos.
- SonarQube: ejecutar, revisar hallazgos y registrar cuales se corrigieron y cuales quedan.

Por cada prueba documentar caso, datos, resultado esperado, resultado obtenido,
fecha/entorno, evidencia y conclusion. No inventar tiempos, porcentajes de cobertura,
analisis de SonarQube ni capturas de herramientas que no se hayan ejecutado.

## 14. Bugs corregidos y limites conocidos

La lista detallada esta en `docs/REVISION_BUGS.md`.
Se corrigieron duplicados por mayusculas con tildes o espacios, cambios de municipio
que rompian asociaciones, sesion danada, mensajes de red/respuestas inesperadas y
borrado fisico desde el administrador.

La comprobacion de duplicados recorre registros y compara en Python. Funciona
para este avance pequeno, pero falta medir rendimiento y resolver duplicados de
creaciones simultaneas mediante una restriccion adecuada en PostgreSQL.
Tampoco hay un esquema de roles y permisos por propietario definido para el producto final.

## 15. Como agregar cada modulo sin empezar otra aplicacion

1. Acordar campos, relaciones, direcciones y reglas.
2. Actualizar turismo/models.py con el modelo y activo.
3. Crear la migracion con makemigrations turismo y revisarla.
4. Crear repository, service, serializer y API siguiendo el modulo de lugares.
5. Registrar URLs y comprobar JWT.
6. Crear template que extienda turismo/base.html y su JavaScript.
7. Agregar el enlace al menu de base.html.
8. Implementar estados de carga, errores y formulario vacio.
9. Probar crear, consultar, PUT/PATCH y DELETE logico desde Thunder/Postman y pantalla.
10. Agregar pruebas, documentar el cambio y solicitar revision por pull request.

Un modulo termina cuando su API y pantalla funcionan juntas, las reglas se
cumplen desde peticiones directas y hay pruebas/evidencia. Un formulario sin API
o una API sin probar no completan el avance.

## 16. Propuesta para repartir el trabajo

Esto no asigna aportes ya hechos: el equipo debe aprobar y ajustar el reparto.

| Integrante | Propuesta de responsabilidad |
| --- | --- |
| Alejandro Rivera | Rutas y eventos, con sus pantallas y pruebas |
| Palencia Florez | Reservas y pruebas de cupos/concurrencia, despues del contrato de eventos |
| Cristian Serrano | Resenas, configuracion PostgreSQL e integracion del avance |
| Los tres | Revision de codigo, pruebas, evidencias, Scrum y documento |

Dependencias: eventos antes de reservas; reservas y eventos antes de resenas.
Pueden preparar formularios y casos de prueba mientras acuerdan las APIs.
SonarQube, rendimiento y el documento necesitan responsables y fechas acordadas.

## 17. Git: guardar y compartir el trabajo propio

Antes de crear una nueva rama o actualizarse, revisar git status y guardar sus cambios.
No copiar la carpeta entera de otro companero encima del proyecto.

En la rama personal, despues de terminar una parte:

```powershell
git status
git add turismo config/urls.py docs
git diff --cached --stat
git commit -m "Agrega el modulo de eventos con pruebas"
git push -u origin alejandro-rivera
```

El mensaje, los archivos y la rama son ejemplos: cambiarlos por los de su tarea.
Palencia debe subir a palencia-florez y Cristian a cristian-serrano.
No crear commits en nombre de otro integrante para simular participacion.

En GitHub abrir un pull request. Cuando main ya tenga el avance comun, usar
main como base y la rama personal como compare. Explicar que cambio y como se probo.
Revisar antes de integrar y verificar el conjunto despues del merge.

Para traer la integracion comun, desde una rama personal con trabajo guardado:

```powershell
git fetch origin
git merge origin/main
```

Hacerlo cuando main ya contenga la base acordada. Resolver conflictos conservando
los cambios de todos. No usar force push como solucion a un conflicto.
Coordinar especialmente models.py, urls.py, el menu y las migraciones.
Si Django detecta ramas de migraciones, revisar el conflicto y, si corresponde,
usar makemigrations --merge. No borrar migraciones publicadas para que deje de fallar.

Compartir codigo, pruebas y migraciones. No compartir .venv, db.sqlite3, .env,
contrasenas, tokens, archivos locales de Thunder ni la configuracion privada de Postman.
.gitignore ya excluye los archivos locales principales.

## 18. Documento y gestion del equipo

Completar con informacion real:

- Problema, comunidad elegida y necesidades consultadas.
- Descripcion y alcance de los seis modulos.
- Justificacion y objetivos general/especificos.
- Gantt con tareas, dependencias, fechas y responsables.
- Presupuesto con supuestos claros.
- Scrum: backlog, tareas por sprint y registro de reuniones/revisiones.
- Plan de pruebas: alcance, herramientas, casos, datos y criterios de aceptacion.
- Resultados de cada herramienta, problemas detectados y correcciones.
- Referencias y formato APA 7; generar y revisar el PDF.

No presentar la propuesta de un modulo como si ya estuviera implementado ni los
datos ficticios de demostracion como trabajo de campo.

## 19. Continuar con o sin un asistente

Sin asistente: leer primero models.py, despues un serializer, servicio, repositorio
y API de lugares. Ejecutar el proyecto y reproducir sus peticiones. Construir un
solo modulo siguiendo ese recorrido y pedir revision a un companero.

Si la profesora autoriza un asistente, pueden darle este contexto y una tarea acotada:

> Trabajamos en Rutas con Historia, un proyecto existente Django REST con interfaz
> HTML/JavaScript/Bootstrap. Lee docs/CONTEXTO_EQUIPO.md y el codigo antes de editar.
> Implementa solamente [MODULO] con los campos y reglas acordados: [DETALLE].
> Conserva lugares, tradiciones, JWT y los comentarios cortos en espanol. Usa las
> capas existentes. Todas las eliminaciones del nuevo modulo deben ser logicas.
> Incluye migraciones necesarias, interfaz, peticiones y pruebas de casos reales.
> No reescribas el proyecto ni cambies de framework. No guardes credenciales.
> No hagas commits, push, merges ni despliegues. Explica los cambios, las pruebas
> ejecutadas y lo que siga pendiente, y entrega los comandos para que yo lo suba.

Quien haga la tarea debe entenderla y poder demostrarla. No pedir errores
intencionales ni inventar resultados o autoria para la entrega.

## 20. Referencias de apoyo

- Django y bases de datos: https://docs.djangoproject.com/en/5.2/ref/databases/
- PostgreSQL, esquemas: https://www.postgresql.org/docs/current/sql-createschema.html
- Pull requests: https://docs.github.com/en/pull-requests/how-tos/create-pull-requests/creating-a-pull-request
- Thunder Client: https://docs.thunderclient.com/protocols/http

Las guias de este repositorio describen el codigo existente. Las propuestas de
los cuatro modulos faltantes deben revisarse con el equipo y la profesora.
