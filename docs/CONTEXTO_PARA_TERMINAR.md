# Contexto para terminar Rutas con Historia

Estado revisado el 10 de diciembre de 2026. Equipo: Cristian Serrano, Alejandro
Rivera y Palencia Florez. Son tres personas distintas.

Repositorio: https://github.com/Gafas3103/ProyectoFinalDjango

## Primero: recuperar el avance correcto

Los cambios recientes estan subidos a `origin/cristian-serrano`, hasta el commit
`840fcf3` (pruebas de rendimiento con k6). `origin/main` sigue en `2c2f23d`.
Por tanto, clonar solamente main todavia no entrega el ultimo avance completo.

Cristian ya integro el trabajo anterior de Alejandro en su rama. Falta integrar
la rama de Cristian en main mediante un Pull Request, conservar sus cambios de
PostgreSQL y k6 y despues actualizar la rama de quien continuara el proyecto.
No usar push --force ni borrar el trabajo de otro integrante.

Para inspeccionar el avance de Cristian desde un clon nuevo:

```powershell
git clone https://github.com/Gafas3103/ProyectoFinalDjango.git
cd ProyectoFinalDjango
git switch --track origin/cristian-serrano
```

Para desarrollar, cada integrante usa su propia rama. Si ya tienes una rama
con trabajo local, revisa `git status` antes de cambiar de rama o integrar.
No recrees ramas existentes ni reemplaces sus archivos sin revisarlos.

## Que hay implementado

Aplicacion de turismo cultural con frontend HTML, JavaScript y Bootstrap, servido
por Django. Backend Django REST Framework con login y renovacion JWT.
Base de datos PostgreSQL. SQLite queda como alternativa para practicar.

Hay seis CRUD de turismo, todos con baja logica:
1. Lugares culturales.
2. Tradiciones locales.
3. Rutas culturales, con paradas ordenadas.
4. Eventos culturales.
5. Reservas, con control de cupos.
6. Resenas, vinculadas a una reserva de un evento ya realizado.

El ejercicio `customers/` es anterior y no cuenta entre esos seis.
`ParadaRuta` es una relacion intermedia: tampoco se cuenta como otro CRUD.

Capas del backend: URL -> API -> serializer -> service -> repository -> models.
Los seis modulos siguen la misma estructura dentro de `turismo/`.
Mapa detallado y explicacion desde cero: `docs/GUIA_DESDE_CERO.md`.

## Resultados ejecutados en el equipo de Cristian

| Prueba | Resultado de la ultima ejecucion documentada |
| --- | --- |
| Django, unitarias y API/integracion | 166 aprobadas sobre PostgreSQL; ninguna omitida |
| Unitarias aisladas en turismo/test_unitarias.py | 19, incluidas en las 166 |
| JavaScript con Node | 24 aprobadas |
| Cypress | 3 archivos, 6 pruebas aprobadas |
| Newman | 40 peticiones, 133 validaciones, cero fallos |
| k6, carga de lectura hasta 10 usuarios virtuales | 1843 peticiones, 0 % errores HTTP, p95 global 158.16 ms |

No sumar las 19 unitarias a las 166: ya estan incluidas. La prueba de reservas
simultaneas corre en PostgreSQL y se omite con SQLite. Comprueba que 12
solicitudes de un cupo no superen los 5 cupos del evento: 5 aceptadas y 7 rechazadas.

k6 mide lecturas con un JWT compartido, datos pequenos y servidor local de
desarrollo. La lista de resenas estaba vacia. No es una prueba de capacidad de
produccion, login masivo ni escrituras bajo carga. El detalle y los JSON reales
estan en `docs/PRUEBAS_RENDIMIENTO.md` y `k6/resultados/`.

Las cifras son evidencia de esas ejecuciones. Volver a ejecutar al modificar el
codigo y actualizar resultados reales; no presentar estas cifras como una corrida
nueva en otro computador.

## Configuracion: cada computador tiene la suya

En Cristian: PostgreSQL 17.12, puerto 5433, usuario `turismo_app`, base normal
`turismo_cultural` y base separada `db_turismo_e2e`.
Las claves estan en `.env`, ignorado por Git. No hay una clave compartida en el repo.

En otro computador: instalar Python, Node/npm, PostgreSQL y k6; crear `.venv`;
instalar `requirements.txt` y `npm ci`; copiar `.env.example` como `.env` y
ajustar la conexion a su propia instalacion. Se puede usar otra version compatible
de PostgreSQL; documentar cual se probo.

Crear la base normal y la base e2e, con propietario y esquema `api_rest`.
El usuario necesita CREATEDB para las bases temporales de las pruebas Django.
Ver instrucciones SQL en `docs/PRUEBA_POSTGRESQL.md`.

Comandos del proyecto:

```powershell
# servidor normal, puerto web 8001
.\scripts\iniciar.ps1 -Base postgres

# servidor e2e en otra terminal, puerto web 8002
.\scripts\iniciar.ps1 -Base e2e -Puerto 8002

# pruebas de Django y JavaScript
.\scripts\pruebas.ps1 -Base postgres

# con el servidor e2e encendido y credenciales e2e definidas
npx cypress run --config baseUrl=http://127.0.0.1:8002
.\scripts\newman.ps1 -Url http://127.0.0.1:8002
.\scripts\rendimiento.ps1 -Perfil humo
.\scripts\rendimiento.ps1 -Perfil carga
```

Para crear usuarios y datos de ejemplo hay que elegir la base en ESA terminal:

```powershell
. .\scripts\entorno.ps1 -Base e2e
python manage.py migrate
python manage.py createsuperuser
python manage.py cargar_lugares_demo
python manage.py cargar_tradiciones_demo
python manage.py cargar_rutas_demo
python manage.py cargar_eventos_demo
python manage.py cargar_resenas_demo TU_USUARIO
```

Las herramientas usan `CYPRESS_USUARIO` y `CYPRESS_CLAVE`. En el equipo de Cristian
hay una ayuda local en `.revision/credenciales_e2e.json`; ese archivo no se sube
y no existira en otro clon. Cada integrante crea su propio usuario e2e.
El puerto web y el de PostgreSQL son distintos: 8002 no es el puerto de la base.

## Que falta para cerrar

### 1. Integracion y revision final

Integrar `cristian-serrano` en main por PR y revisar que se conservan los scripts,
`.env.example`, la prueba reforzada de concurrencia y los archivos de k6.
Comprobar desde un clon limpio que la instalacion se puede repetir.

### 2. SonarQube: ejecutado en local

SonarQube Community Build 26.12.0 y SonarScanner CLI 8.0.1 analizaron el codigo
local. El informe de Coverage.py queda en `coverage.xml`; 166 pruebas pasaron,
con 97.19% de lineas y 96.43% de ramas Python. SonarQube quedo en Quality Gate
OK y no reporta bugs, vulnerabilidades ni code smells activos. Su cobertura
total es 50.6% porque no se genero cobertura de frontend. El informe completo
esta en `docs/SONAR_COBERTURA.md`.

Comando para regenerar la cobertura:

```powershell
. .\scripts\entorno.ps1 -Base postgres
python -m pip install -r requirements-dev.txt
.\scripts\cobertura.ps1 -Base postgres
```

Para repetirlo en otro equipo, instalar Java, SonarQube y scanner, generar la
cobertura y configurar el token en esa terminal. No subir el token. No ocultar
codigo propio para mejorar las cifras.

Referencias para esa tarea:
- https://coverage.readthedocs.io/en/latest/commands/cmd_run.html
- https://docs.sonarsource.com/sonarqube-server/analyzing-source-code/test-coverage/python-test-coverage

### 3. Dependencias y evidencias

`npm audit` se ejecuto el 11 de diciembre de 2026: 19 avisos en total
(6 moderados, 12 altos y 1 critico), todos en dependencias indirectas de Newman.
La correccion propuesta por npm baja Newman a 4.6.1, un cambio mayor; no se aplico
automaticamente porque puede afectar la coleccion y las pruebas. El equipo debe
decidir una actualizacion compatible, repetir Newman y Cypress y documentar el
resultado. `npm audit --omit=dev` no encontro vulnerabilidades de produccion;
los avisos afectan herramientas de desarrollo. Mantener evidencia sin
contrasenas, JWT ni tokens de herramientas.

El README y REVISION_BUGS incluyen los resultados de Sonar. Revisar cambios y
evidencias desde un clon limpio antes de integrar.
Consolidar versiones, fechas, comandos, resultados y analisis de todas las pruebas.

### 4. Documento final y presentacion

El PDF APA 7 sigue pendiente y lo redacta el equipo. La consigna exige trabajo
propio y fija restricciones sobre similitud e IA; esta nota tecnica no es ese PDF.
Incluir planteamiento, descripcion, justificacion, objetivos, Gantt, presupuesto,
Scrum y plan de pruebas. Agregar diagrama relacional, resultados y analisis como
apoyo tecnico, y verificar la rubrica final de la profesora.

Ensayar que todos puedan mostrar un CRUD en la pantalla, repetirlo por API y
explicar las capas y el borrado logico. No decir que hay 166 pruebas unitarias
aisladas ni que k6 midio la capacidad maxima: son afirmaciones distintas.

## Limites conocidos que conviene conservar a la vista

- La comparacion de nombres duplicados recorre registros. No tiene resuelta
  toda la competencia entre creaciones simultaneas con restricciones de BD.
- La prueba de reservas simultaneas cubre creacion; no todas las combinaciones
  concurrentes de editar, cancelar o cambiar eventos.
- Las pantallas usan JavaScript separado por modulo, con codigo repetido.
- No hay despliegue de produccion verificado en este avance.
- No inventar porcentajes de cobertura, resultados de Sonar ni capturas de pruebas.

## Forma de entregar el trabajo que falta

Trabajar en la rama propia, hacer cambios pequenos, ejecutar las pruebas que
correspondan, documentar evidencia y abrir PR a main. Evitar archivos locales,
`.env`, credenciales, `.venv`, `node_modules` y bases de datos en los commits.
