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

## Hallazgos de las pruebas funcionales, de API y de entorno (9 y 10 de diciembre de 2026)

| Problema reproducido | Correccion | Comprobacion |
| --- | --- | --- |
| Las migraciones y las 166 pruebas se ejecutaron sobre SQLite creyendo que era PostgreSQL: las variables `DB_*` no estaban definidas en esa terminal | Comprobar el motor con `connection.vendor` antes de probar y crear `scripts/iniciar.ps1` y `scripts/pruebas.ps1`, que fijan la base | La salida mostro `postgresql db_turismo` y la prueba de concurrencia de reservas dejo de omitirse |
| Cypress 16 fallo con "Your project does not contain a default supportFile" | Agregar `supportFile: false` en `cypress.config.js` | Cypress abrio y listo los archivos de prueba |
| Cypress 16 fallo con "Cypress.env() was removed in Cypress version 16.0.0" | Leer usuario y clave con `cy.env([...])` en lugar de `Cypress.env()` | `npx cypress run`: 3 archivos, 6 pruebas aprobadas |
| Newman marcaba "request url is empty" en todas las peticiones de la coleccion | En `postman/Turismo.newman.collection.json` la direccion va como texto y no como objeto con solo `raw` | Newman: 40 peticiones, 133 validaciones, 0 fallos |
| Una segunda corrida de Newman fallaba al crear la resena (ya existia una vigente por reserva) | Agregar la peticion 39, que elimina la resena al terminar | Tres corridas seguidas sin fallos |
| `npm install` reporto 19 vulnerabilidades (6 moderadas, 12 altas, 1 critica) | Sin cambios por ahora: son dependencias de Cypress y Newman, solo de desarrollo; `npm audit fix` puede romper las pruebas | Pendiente de revisar con `npm audit` y documentar |

Notas:
- Ninguno de estos hallazgos fue un defecto de la aplicacion: eran del entorno y de las herramientas de prueba.
- Las pruebas de Cypress y Newman limpian lo que crean (cancelan la reserva, eliminan la resena) para poder repetirse.
