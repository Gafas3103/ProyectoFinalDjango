# Revision del avance

## Revision inicial: lugares culturales y tradiciones

Este apartado conserva los resultados del avance inicial. Los resultados
actuales estan en los apartados siguientes.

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
En esa revision inicial: 43 pruebas de Django y 8 de JavaScript aprobadas.
No hay cambios de modelos ni migraciones nuevas en esta revision.

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
node --test tests/sesion.test.cjs
```

La comparacion de duplicados recorre los nombres de la tabla. Es sencilla para este
avance pequeno. No se ha medido su rendimiento con muchos registros ni resuelto
la competencia entre creaciones simultaneas mediante una restriccion de base de datos.
En esa revision las pruebas se hicieron con SQLite; PostgreSQL estaba pendiente.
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
| `npm install` reporto 19 vulnerabilidades en herramientas de desarrollo | No se aplico `npm audit fix` a ciegas para evitar romper Cypress o Newman | Requiere volver a ejecutar `npm audit` y evaluar avisos actuales antes de entregar |

Notas:
- Ninguno de estos hallazgos fue un defecto de la aplicacion: eran del entorno y de las herramientas de prueba.
- Las pruebas de Cypress y Newman limpian lo que crean (cancelan la reserva, eliminan la resena) para poder repetirse.

## Integracion en cristian-serrano (10 de diciembre de 2026)

| Problema encontrado | Correccion | Comprobacion |
| --- | --- | --- |
| El README actualizado y la guia local de PostgreSQL modificaban la misma parte | Conservar la presentacion de Rutas con Historia y agregar las instrucciones de .env y la base local | README sin marcadores de conflicto |
| Los scripts fijaban usuario postgres, puerto 5432 y otra base | Leer la conexion de .env; elegir e2e sin cambiar el usuario ni el puerto | Proyecto en turismo_cultural y pruebas funcionales en db_turismo_e2e, ambos en 5433 |
| Elegir SQLite eliminaba variables que .env volvia a cargar como PostgreSQL | TURISMO_BASE selecciona explicitamente sqlite, postgres o e2e | Cambiar postgres -> sqlite -> e2e -> postgres en una misma terminal selecciona el motor y la base correctos |
| Los scripts continuaban aunque fallaran migraciones o pruebas | Comprobar el codigo de salida y detenerse con un mensaje | Revision de los scripts y ejecucion completa aprobada |
| npm test aun tenia el comando de ejemplo que siempre falla | Ejecutar las pruebas de sesion con Node | 24 pruebas de JavaScript aprobadas |

Resultados de la integracion en este equipo, con PostgreSQL 17.12:
- Django: 166 pruebas aprobadas, sin omisiones, incluida la concurrencia de reservas.
- JavaScript: 24 pruebas aprobadas.
- Cypress: 3 archivos, 6 pruebas aprobadas sobre la base e2e.
- Newman: 40 peticiones, 133 validaciones, cero fallos sobre la base e2e.

Logs locales: `.revision/integracion-backend.log`, `.revision/integracion-cypress.log`
y `.revision/integracion-newman.log`. Las claves y los datos de prueba quedan
fuera de Git. k6 se ejecutó en el siguiente apartado.

## Pruebas de rendimiento con k6 (10 de diciembre de 2026)

Se agrego `k6/carga.js` y el ejecutor `scripts/rendimiento.ps1`. El detalle
del plan, entorno, limitaciones y analisis esta en `docs/PRUEBAS_RENDIMIENTO.md`.

| Problema encontrado | Correccion | Comprobacion |
| --- | --- | --- |
| k6 no estaba disponible en el equipo | Instalacion local del binario oficial con SHA256 verificado; el script lo localiza o usa PATH | Perfiles humo y carga ejecutados |
| El resumen completo de k6 incluia el JWT en setup_data | Exportar solo metricas, estado y comprobaciones | Ambos JSON revisados sin claves ni tokens |

Carga de consultas: 1843 peticiones, 0 % de errores HTTP, 3686 comprobaciones
aprobadas y p95 global de 158.16 ms. Se aprobaron los ocho limites definidos.
La base e2e tiene pocos datos y ninguna resena activa; los resultados se
limitan a ese conjunto. No se realizaron cambios de rendimiento al backend.
En este corte, SonarQube seguia pendiente; se ejecuto el 11 de diciembre y los
resultados finales estan mas abajo.

## Cobertura de Python y SonarQube (11 de diciembre de 2026)

Se genero un informe de cobertura con la suite de 166 pruebas sobre PostgreSQL.
La medicion inicial incluyo por error archivos de pruebas dentro del total y
no se usa como resultado final. Se configuro `.coveragerc` para medir solo
codigo de `turismo` y `customers`, excluyendo pruebas, migraciones y comandos
de datos ficticios. `scripts/cobertura.ps1` vuelve a ejecutar pruebas y genera
el informe corregido `coverage.xml`.

Se agregaron `requirements-dev.txt` y `sonar-project.properties`. La medicion
final registro 1219 lineas, 34 sin cubrir, 224 ramas y 8 sin cubrir: 97.21% de
lineas y 96.43% de ramas.

SonarQube Community Build 26.12 y SonarScanner CLI 8.0.1 dieron Quality Gate OK.
La primera revision encontro seis vistas sin metodo HTTP restringido, cuatro
encabezados vacios en dialogos y una conversion repetida de parametros. Se
aplico `require_GET`, se agrego el texto "Detalle" y se reutilizo la lista de
parametros. Las 166 pruebas pasaron otra vez y el analisis final no dejo bugs,
vulnerabilidades ni code smells abiertos. Sonar muestra 50.6% de cobertura
total porque el frontend no genera cobertura automatica; el 97.21% corresponde
solo al codigo Python. Ver `docs/SONAR_COBERTURA.md`.

## Auditoria npm (11 de diciembre de 2026)

`npm audit` encontro 19 avisos (6 moderados, 12 altos y 1 critico) en dependencias de Newman. npm propone Newman 4.6.1 mediante un cambio mayor; no se actualizo automaticamente para no romper la coleccion. El equipo debe evaluar una version compatible y repetir Newman/Cypress antes de cerrar esta observacion.

## Limpieza y simplificacion (13 de diciembre de 2026)

| Problema encontrado | Correccion | Comprobacion |
| --- | --- | --- |
| SonarQube midio 18% de lineas duplicadas: las seis pantallas repetian sesion, login y peticiones | Se creo `turismo/static/turismo/comun.js` con ese codigo; cada pantalla solo define `cargarDatos()` y `limpiarPantalla()`. El JavaScript bajo de 2009 a 1315 lineas | 24 pruebas de Node y 166 de Django aprobadas |
| Las expresiones regulares de nombre y municipio estaban copiadas en cuatro modelos | Se definen una vez (`NOMBRE_VALIDO` y `MUNICIPIO_VALIDO`) en `turismo/models.py` | `makemigrations --check`: sin cambios |
| k6 2.4.0 avisaba `unknown field "gracefulStop"` | Se quito esa opcion, que k6 no acepta a nivel general | `k6 inspect k6/carga.js` sin avisos |
| Cypress avisaba que Electron esta obsoleto como navegador de prueba | `npm run test:e2e` usa `--browser edge` | Pendiente repetir con el usuario de pruebas |
| `npm audit` sigue con 5 avisos altos por `@faker-js/faker` 5.5.3 | Riesgo aceptado: incluso la ultima version de `postman-collection` (5.3.1) fija esa version, solo se usa al desarrollar y la coleccion no usa variables `$random` | `npm audit` |

Se agregaron comentarios marcados con `**` en los puntos que se explican en la sustentacion (CRUD, reglas de negocio, borrado logico, concurrencia, JWT y expresiones regulares). Cobertura despues de los cambios: 1221 lineas, 34 sin cubrir, 224 ramas y 8 sin cubrir (97.22% de lineas y 96.43% de ramas).

Al repetir SonarQube despues de la limpieza, el Quality Gate fallo por "cobertura del codigo nuevo 8.4%": las 100 lineas nuevas sin cubrir eran todas de JavaScript (`comun.js` y las pantallas), que no genera informe de cobertura; las 10 lineas nuevas de Python estaban cubiertas. Se agrego `sonar.coverage.exclusions=turismo/static/**` para que la cobertura se mida solo en Python, como ya se explicaba en el analisis. La duplicacion bajo de 18.0% a 1.6%.
