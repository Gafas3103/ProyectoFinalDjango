# Avance 3: rutas culturales

Modulo propuesto en la guia del equipo (seccion 11-A). Los campos y reglas deben
confirmarse con el equipo y la profesora; los datos de ejemplo son ficticios.

## Datos

RutaCultural: id, nombre, municipio, descripcion (20 a 2000), duracion_minutos (1 a 1440),
lugares (lista de IDs en el orden del recorrido) y activo.
ParadaRuta es la relacion intermedia (ruta, lugar, orden) y no es uno de los seis CRUD.

## Reglas

- Al menos un lugar y sin repetir lugares en la misma ruta.
- Al asociar, los lugares deben estar activos y ser del mismo municipio de la ruta.
- Si un lugar se desactiva despues, la parada se conserva y la ruta se puede seguir editando.
- No se repite nombre y municipio (incluye inactivas, sin importar mayusculas, tildes ni espacios).
- No se edita una ruta inactiva.
- Un lugar que hace parte de una ruta (incluso inactiva) no puede cambiar de municipio.
- DELETE desactiva la ruta; sus paradas se conservan. El administrador no borra rutas.

## API (requiere JWT)

| Ruta | Metodos |
| --- | --- |
| /api/rutas/ | GET (activas), POST |
| /api/rutas/ID/ | GET, PUT, PATCH, DELETE |
| /api/rutas/?incluir_inactivas=1 | GET incluyendo inactivas |

Ejemplo de POST:

```json
{
  "nombre": "Recorrido de la memoria",
  "municipio": "Municipio de ejemplo",
  "duracion_minutos": 90,
  "descripcion": "Ruta ficticia para recorrer los lugares culturales de la comunidad.",
  "lugares": [1, 2]
}
```

La respuesta agrega `paradas`: orden, lugar, lugar_nombre y lugar_activo.
PATCH sin `lugares` conserva las paradas; con `lugares` las reemplaza.

## Pantalla y datos de ejemplo

Pantalla: http://127.0.0.1:8001/rutas/ (menu "03 · Rutas culturales").
Ejemplos: `manage.py cargar_rutas_demo` (necesita `cargar_lugares_demo`).

## Pruebas

turismo/test_rutas.py: 10 pruebas unitarias del servicio con repositorio falso (sin base
de datos) y 14 pruebas de API. tests/sesion.test.cjs tambien revisa rutas.js.
Peticiones: carpeta "API Django - practica" (40 a 46) y thunder/Turismo.postman_collection.json.
La suite completa en PostgreSQL alcanzo 97.21% de cobertura de lineas Python.
SonarQube analiza este modulo como parte del proyecto; ver `docs/SONAR_COBERTURA.md`.
