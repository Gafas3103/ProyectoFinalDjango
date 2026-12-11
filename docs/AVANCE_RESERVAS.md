# Avance 5: reservas

Modulo propuesto en la guia del equipo (seccion 11-C). Campos y reglas por confirmar con
el equipo y la profesora. En el reparto propuesto las reservas son de Palencia Florez:
este avance es una base para que el equipo la revise y la ajuste.

## Datos

Reserva: id, evento, usuario, cantidad (1 a 10), estado (confirmada o cancelada),
creada y activo. La respuesta agrega evento_nombre, evento_fecha, usuario_nombre y
total (cantidad por precio del evento).

## Reglas

- El usuario siempre es quien hace la peticion (request.user); si el cliente envia otro, se ignora.
- El evento debe estar activo y no haber ocurrido.
- Los cupos se calculan con las reservas confirmadas: no se supera cupos_totales.
- Una reserva confirmada por persona y evento (restriccion en la base y regla del servicio);
  para cambiar los cupos se edita la cantidad, para otro evento se cancela y se crea otra.
- Cambiar la cantidad descuenta los cupos de la propia reserva antes de comprobar.
- DELETE cancela (estado cancelada, activo false) y el registro se conserva. Repetirlo responde
  204 sin cambiar nada, asi los cupos no se liberan dos veces.
- No se cancela ni se edita una reserva de un evento ya realizado, ni una cancelada.
- Cada persona ve y gestiona solo sus reservas; las de otros responden 404. El administrador
  (is_staff) ve y gestiona todas.
- Un evento con reservas confirmadas no se desactiva y sus cupos no bajan de lo reservado.
  Para cancelar un evento hay que resolver primero sus reservas (decision pendiente del equipo).

## Capacidad y concurrencia

La reserva se crea dentro de transaction.atomic y bloquea la fila del evento con
select_for_update antes de contar cupos. En PostgreSQL esto evita el sobrecupo con peticiones
simultaneas. SQLite no bloquea filas, por eso la prueba simultanea
(`ReservasSimultaneasTests`, 12 hilos y 5 cupos) se omite en SQLite y NO se ha ejecutado:
queda pendiente hasta tener PostgreSQL configurado.

## API (requiere JWT)

| Ruta | Metodos |
| --- | --- |
| /api/reservas/ | GET (confirmadas), POST |
| /api/reservas/ID/ | GET, PUT, PATCH (cantidad), DELETE (cancelar) |
| /api/reservas/?incluir_canceladas=1 | GET incluyendo canceladas |

```json
{ "evento": 1, "cantidad": 2 }
```

## Pantalla

http://127.0.0.1:8001/reservas/ (menu "05 · Reservas"): elegir evento, cantidad y total
estimado; lista de reservas con cambiar cupos y cancelar. Los eventos de ejemplo salen de
`manage.py cargar_eventos_demo`.

## Pruebas

turismo/test_reservas.py: 12 pruebas unitarias del servicio (repositorio falso y fecha inyectada),
14 de API y 1 de concurrencia (omitida en SQLite). reservas.js entra en las pruebas de JavaScript.
Peticiones: "API Django - practica" 60 a 66 y la coleccion de Thunder.
Cobertura Python: 97.19% de lineas y 96.43% de ramas. SonarQube quedo en Quality Gate OK; detalle en `docs/SONAR_COBERTURA.md`.
