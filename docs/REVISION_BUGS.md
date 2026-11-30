# Revision del avance

Alcance: lugares culturales y tradiciones. Se conserva el ejercicio de clientes.

| Problema reproducido | Correccion | Comprobacion |
| --- | --- | --- |
| SQLite permitia duplicados con tildes al cambiar mayusculas | Comparar nombres y municipios con `casefold()` | Pruebas con SALÓN/Salón y DÍA/Día |
| Espacios repetidos permitian duplicar un nombre | Comparar usando una sola separacion entre palabras | Pruebas con nombres que contienen espacios extra |
| Cambiar el municipio del lugar dejaba una tradicion vinculada a otro municipio | Impedir ese cambio mientras existan tradiciones asociadas, incluso inactivas | Dos pruebas de cambios rechazados y dos de cambios permitidos |
| Una sesion JSON danada detenia el JavaScript | Validar los tokens y limpiar la sesion ilegible | Pruebas de JavaScript en los dos modulos |
| Una falla de conexion mostraba un mensaje tecnico | Explicar que se debe comprobar el servidor del puerto 8001 | Pruebas con red simulada |
| Una respuesta HTML del servidor se intentaba leer como JSON | Mostrar un mensaje claro y remitir a la terminal | Pruebas con respuesta inesperada |
| El administrador de Django permitia borrar fisicamente | Deshabilitar el permiso de eliminar en ambos modelos | Peticiones al administrador devuelven 403 y conservan los registros |

Los casos de regresion nuevos reprodujeron los fallos antes de corregirlos.
Despues: 43 pruebas de Django y 8 de JavaScript aprobadas.
No hay cambios de modelos ni migraciones nuevas en esta revision.

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
node --test tests/sesion.test.cjs
```

La comparacion de duplicados recorre los nombres de la tabla. Es sencilla para este
avance pequeno. No se ha medido su rendimiento con muchos registros ni resuelto
la competencia entre creaciones simultaneas mediante una restriccion de base de datos.
Las pruebas se hicieron con SQLite; PostgreSQL sigue pendiente.
Tambien se completo un ensayo HTTP de las 15 peticiones de la coleccion de Thunder.
En Thunder Client se verifico visualmente el 401 esperado de la peticion sin token.

Referencias:
- https://www.sqlite.org/quirks.html#sqlite_does_not_do_full_unicode_case_folding_by_default
- https://docs.thunderclient.com/protocols/http
