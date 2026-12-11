# PostgreSQL y reservas simultaneas

Verificado el 10 de diciembre de 2026. Es una nota tecnica del avance.

## Configuracion local

- PostgreSQL 17.12, escuchando solo en `127.0.0.1:5433`.
- Base: `turismo_cultural`. Usuario de la aplicacion: `turismo_app`.
- Esquema de la base del proyecto: `api_rest`.
- Archivos del servidor: `%LOCALAPPDATA%\TurismoPostgres`.
- Conexion: `.env` en la raiz del proyecto. No se sube a GitHub.
- Django lee `.env` con python-dotenv. Las variables de la terminal tienen prioridad.
- El usuario de la aplicacion tiene permiso CREATEDB para crear la base de pruebas.
  No es superusuario. Este permiso es para desarrollo y pruebas.

Se usaron los binarios de Windows enlazados desde la
[pagina oficial de PostgreSQL](https://www.postgresql.org/download/windows/),
publicados por [EDB](https://www.enterprisedb.com/download-postgresql-binaries).
Se verifico el SHA256 de la descarga contra el archivo publicado por EDB.

Se conservaron 1 usuario, 5 lugares, 5 tradiciones y los registros del ejercicio
de clientes. El usuario conserva su clave anterior. El SQLite original sigue
en `db.sqlite3`. Hay una copia previa y una exportacion en `.revision/`, fuera
de Git. No se copian las sesiones: si hace falta, vuelve a iniciar sesion.

## Iniciar en este equipo

Desde la carpeta del proyecto, en PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\iniciar_postgres.ps1
.\.venv\Scripts\python.exe manage.py runserver 8001
```

El script inicia la instalacion local si esta detenida. Despues de reiniciar
Windows hay que ejecutarlo de nuevo. No instala un servicio de Windows.
El otro proyecto puede seguir usando su base y el puerto 8000.

## Verificar

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test turismo.test_reservas.ReservasSimultaneasTests --verbosity 2
.\.venv\Scripts\python.exe manage.py test
```

La prueba crea un evento de 5 cupos y 12 usuarios. Una barrera hace que los 12
hilos esperen antes de enviar sus peticiones a la API. Cada usuario pide 1 cupo.
Los errores de los hilos se comunican a la prueba y cada conexion se cierra.

Resultado comprobado:

| Comprobacion | Resultado |
| --- | --- |
| Reservas aceptadas, HTTP 201 | 5 |
| Reservas rechazadas por cupos, HTTP 400 | 7 |
| Reservas activas guardadas | 5 |
| Suite completa de backend | 166 pruebas aprobadas, ninguna omitida |
| Migraciones de turismo | Las 6 aplicadas |
| Cambios de modelos sin migracion | Ninguno |
| GET con JWT en los 6 modulos | HTTP 200 en todos |

La transaccion y `select_for_update()` bloquean el evento mientras se consultan
los cupos y se guarda una reserva. La siguiente solicitud espera y consulta los
cupos actualizados. La prueba se ejecuta en una base temporal independiente:
`test_turismo_cultural`; no llena la base que se usa para la demostracion.

El resultado cubre creaciones simultaneas. No mide carga sostenida, tiempos de
respuesta ni todas las combinaciones de edicion y cancelacion simultaneas.
No sustituye las pruebas de rendimiento pendientes.
El log completo de esta ejecucion esta en `.revision/postgres-tests.log`.

## Integracion de las pruebas del equipo

La aplicacion normal usa `turismo_cultural` en el puerto web 8001.
Para Cypress y Newman se preparo `db_turismo_e2e`, en el mismo PostgreSQL del
puerto 5433, con un servidor web separado en 8002. No se cambiaron los datos
de la aplicacion normal para estas pruebas.

```powershell
.\scripts\iniciar.ps1 -Base postgres
```

En otra terminal, para el servidor de pruebas:

```powershell
.\scripts\iniciar.ps1 -Base e2e -Puerto 8002
```

En una tercera terminal, en este equipo, cargar las credenciales locales de
pruebas sin imprimirlas y ejecutar las herramientas:

```powershell
. .\scripts\entorno.ps1 -Base e2e
$datos = Get-Content .revision\credenciales_e2e.json -Raw | ConvertFrom-Json
$env:CYPRESS_USUARIO = $datos.usuario
$env:CYPRESS_CLAVE = $datos.clave
npx cypress run --config baseUrl=http://127.0.0.1:8002
.\scripts\newman.ps1 -Url http://127.0.0.1:8002
```

Ese archivo de credenciales solo existe en este computador y esta ignorado
por Git. En otro computador hay que crear su usuario e2e y definir las dos
variables en la terminal. Node y npm se instalaron localmente en
`%LOCALAPPDATA%\TurismoNode`; los scripts los localizan si no estan en PATH.

La integracion paso 166 pruebas de Django (ninguna omitida), 24 de JavaScript,
6 de Cypress y 133 validaciones en las 40 peticiones de Newman. Sus logs estan
en `.revision/integracion-*.log`. No se hizo una medicion de rendimiento.

## En el equipo de un companero

Instalar PostgreSQL desde la pagina oficial y crear un usuario y una base propios.
Con una conexion de administrador, fuera de una transaccion, por ejemplo:

```sql
CREATE ROLE turismo_app LOGIN CREATEDB PASSWORD 'elige_una_clave_local';
CREATE DATABASE turismo_cultural OWNER turismo_app;
```

Despues, conectado a `turismo_cultural` como su propietario:

```sql
CREATE SCHEMA api_rest AUTHORIZATION turismo_app;
```

Copiar `.env.example` como `.env`, poner la clave elegida y el puerto de su
instalacion (normalmente 5432; en este equipo se eligio 5433). Luego:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py test
```

El script de arranque es para la instalacion portable de este equipo. Si usan
el instalador normal, el servicio de PostgreSQL se inicia desde Windows.
