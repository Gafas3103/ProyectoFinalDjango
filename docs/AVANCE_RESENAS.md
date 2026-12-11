# Avance 6: reseñas

Último de los seis módulos. Cada persona opina sobre un evento al que asistió.

## Datos

Reseña: id, reserva, calificacion (1 a 5), comentario (10 a 1000 caracteres), creada y activo.
La respuesta agrega evento, evento_nombre, usuario, usuario_nombre y puede_editar
(verdadero si quien consulta es el autor o un administrador, lo usa la pantalla para mostrar los botones).

## Reglas

- La reseña se ata a una **reserva**, no a un usuario: así solo opina quien asistió y la autoría sale de la reserva.
- La reserva debe ser de quien hace la petición (también para un administrador), estar confirmada y
  ser de un evento que ya se realizó. Si la reserva es de otra persona o no existe, el mensaje es el mismo.
- Una reseña vigente por reserva (restricción en la base `una_resena_activa_por_reserva` y regla del servicio,
  con la fila de la reserva bloqueada durante la transacción).
- Las reseñas vigentes las ve cualquier persona autenticada. Se filtran con `?evento=ID` y `?mias=1`.
- Editar (PUT o PATCH) cambia solo calificación y comentario; la reserva no se puede cambiar.
- Solo el autor o un administrador edita o elimina; otra persona recibe 403.
- DELETE es baja lógica (activo false): el registro se conserva y repetirlo responde 204 sin cambiar nada.
  Tras eliminar, la persona puede escribir otra reseña para la misma reserva.
- Las reseñas eliminadas solo las ve su autor o un administrador con `?incluir_inactivas=1`.

## Direcciones

| Ruta | Métodos |
| --- | --- |
| `/api/resenas/` | GET listar, POST crear |
| `/api/resenas/ID/` | GET, PUT, PATCH, DELETE |
| `/resenas/` | Pantalla |

## Cómo probarlo en pantalla

Los eventos de ejemplo son futuros y no se pueden reseñar. Este comando crea un evento ficticio que ya
se realizó y una reserva a nombre de tu usuario (no duplica si se repite):

```powershell
python manage.py cargar_resenas_demo TU_USUARIO
```

En Thunder o Postman, el id de esa reserva (`GET /api/reservas/`) va en la variable `reserva_pasada_id`.

## Pruebas

`turismo/test_resenas.py`: 10 unitarias del servicio con repositorio falso y 18 de la API
(JWT, datos inválidos, permisos, filtros, baja lógica). Con ellas la suite pasa de 138 a 166.
No hay una prueba de concurrencia especifica para reseñas; la prueba concurrente exigida para reservas ya se ejecuto en PostgreSQL.
