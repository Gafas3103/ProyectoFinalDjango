# Avance 4: eventos culturales

Modulo propuesto en la guia del equipo (seccion 11-B). Campos y reglas por confirmar con
el equipo y la profesora; los datos de ejemplo son ficticios.

## Datos

EventoCultural: id, nombre, descripcion (20 a 2000), lugar, tradicion (opcional),
fecha_hora, cupos_totales (1 a 10000), precio (0 o mas, 2 decimales) y activo.
La respuesta agrega lugar_nombre, tradicion_nombre, cupos_ocupados, cupos_disponibles y
realizado (la fecha ya paso).

## Reglas

- La fecha y hora deben ser futuras al programar o al cambiar la fecha. Se comparan como
  fechas con zona horaria (America/Bogota), no como texto. Un evento ya realizado se
  puede corregir sin tocar la fecha.
- El lugar debe estar activo al programar; si ya estaba y luego se desactiva, se conserva.
- La tradicion es opcional, debe estar activa al relacionarla y ser del mismo municipio del lugar.
- No se repite nombre, lugar y fecha (sin importar mayusculas ni espacios, incluye inactivos).
- No se puede dejar menos cupos que los ocupados por reservas confirmadas.
- Un evento con reservas confirmadas no se desactiva hasta cancelarlas.
- No se edita un evento inactivo. DELETE lo desactiva; el administrador no lo borra.
- Un lugar o una tradicion con eventos no puede cambiar de municipio.
- Regla implementada: un evento con reservas confirmadas no se puede desactivar. El equipo debe cancelar primero las reservas; no se cancelan automaticamente.

## API (requiere JWT)

| Ruta | Metodos |
| --- | --- |
| /api/eventos/ | GET (activos), POST |
| /api/eventos/ID/ | GET, PUT, PATCH, DELETE |
| /api/eventos/?incluir_inactivos=1 | GET incluyendo inactivos |

```json
{
  "nombre": "Noche de relatos",
  "descripcion": "Encuentro ficticio para compartir relatos de la comunidad.",
  "lugar": 1,
  "tradicion": null,
  "fecha_hora": "2027-03-20T18:00:00-05:00",
  "cupos_totales": 40,
  "precio": "15000.00"
}
```

## Pantalla y datos de ejemplo

Pantalla: http://127.0.0.1:8001/eventos/ (menu "04 · Eventos culturales").
Ejemplos: `manage.py cargar_eventos_demo` (necesita lugares y tradiciones de ejemplo).

## Pruebas

turismo/test_eventos.py: 12 pruebas unitarias del servicio con repositorio falso y la
fecha inyectada (sin base de datos) y 14 pruebas de API. eventos.js entra en las pruebas
de JavaScript. Peticiones: "API Django - practica" 50 a 56 y la coleccion de Thunder.
Cobertura Python: 97.19% de lineas y 96.43% de ramas. SonarQube quedo en Quality Gate OK; detalle en `docs/SONAR_COBERTURA.md`.
