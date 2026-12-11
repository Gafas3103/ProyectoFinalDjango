# Pruebas de rendimiento con k6

## Proposito y alcance

Medir las consultas de los seis modulos con JWT sobre PostgreSQL. Cada usuario
virtual consulta lugares, tradiciones, rutas, eventos, reservas y resenas, en
ese orden. Luego espera un segundo antes de repetir. Son seis GET por vuelta.
No se crean, editan ni eliminan registros durante la carga.

El login se realiza una vez antes de empezar. Los usuarios virtuales comparten
el token del usuario e2e: se mide la carga de las consultas, no la capacidad del
login ni la concurrencia entre usuarios con permisos diferentes.

Archivo: `k6/carga.js`. Ejecutor de PowerShell: `scripts/rendimiento.ps1`.
No se necesitan dependencias de npm para k6.

## Plan y criterios

| Perfil | Usuarios virtuales | Duracion programada |
| --- | --- | --- |
| humo | 1 | 10 segundos |
| carga | De 1 a 5, luego a 10, mantener 10 y bajar a 0 | 60 segundos |

Etapas de carga: 10 segundos hasta 5 usuarios, 20 segundos hasta 10,
20 segundos manteniendo 10 y 10 segundos hasta 0. El login y el cierre de
iteraciones pueden agregar tiempo a la duracion total.

Criterios propuestos para este avance, definidos antes de ejecutar:

- Menos del 1 % de peticiones HTTP fallidas.
- 100 % de comprobaciones correctas: login, HTTP 200 y respuesta como lista JSON.
- Percentil 95 menor a 1000 ms en cada uno de los seis modulos.

El percentil 95 indica el tiempo por debajo del cual queda aproximadamente el
95 % de las respuestas medidas. Se revisa por modulo para que un modulo lento
no quede oculto entre consultas rapidas. k6 devuelve un codigo distinto de cero
si se incumple un limite y el script de PowerShell informa el fallo.

## Ejecutar en este computador

El ejecutable k6 2.4.0 esta en `%LOCALAPPDATA%\TurismoK6`, fuera del repositorio.
Se descargo de las publicaciones oficiales de Grafana y se verifico el SHA256.
En otro computador se puede instalar desde PowerShell:

```powershell
winget install k6 --source winget
```

Despues de instalar, abrir otra terminal. Preparar la base e2e y los datos como
indica `docs/PRUEBA_POSTGRESQL.md`. El servidor de pruebas se inicia con:

```powershell
.\scripts\iniciar.ps1 -Base e2e -Puerto 8002
```

En otra terminal, desde la carpeta del proyecto:

```powershell
.\scripts\rendimiento.ps1 -Perfil humo
.\scripts\rendimiento.ps1 -Perfil carga
```

En este equipo se leen automaticamente las credenciales de pruebas de
`.revision/credenciales_e2e.json`. En otro computador definirlas primero:

```powershell
$env:CYPRESS_USUARIO = Read-Host 'Usuario de la base e2e'
$clave = Read-Host 'Clave del usuario e2e' -AsSecureString
$env:CYPRESS_CLAVE = [System.Net.NetworkCredential]::new('', $clave).Password
```

Para otra direccion local, usar `-Url http://127.0.0.1:PUERTO`.
La aplicacion normal sigue en el puerto 8001; la prueba usa 8002 por defecto.

## Evidencia y limites de la medicion

Los resúmenes se guardan en `k6/resultados/humo.json` y
`k6/resultados/carga.json`, con fecha UTC, perfil, direccion y metricas reales.
Cada ejecucion reemplaza el resumen de su perfil. No contienen claves, tokens
ni el contenido de las respuestas. Los logs detallados de esta ejecucion estan
en `.revision/k6-humo.log` y `.revision/k6-carga.log`, fuera de Git.

Entorno: Windows, Python 3.13.17, Django 5.2.19, PostgreSQL 17.12 y servidor
de desarrollo de Django sin recarga automatica. k6 y el servidor corren en el
mismo computador, con Intel Core i5-14450HX y 16 procesadores logicos.
Base usada: `db_turismo_e2e`, con un conjunto pequeno de datos ficticios.

Esta prueba no determina el maximo de usuarios que soporta la aplicacion.
Tampoco mide escrituras, carga sostenida durante horas, un despliegue de
produccion ni una base con miles de registros. Para esos casos hacen falta
otras ejecuciones y un entorno representativo.

## Resultados del 10 de diciembre de 2026

Ejecucion de carga terminada a las 21:38, hora de Colombia. El JSON guarda la
misma fecha en UTC: `2026-12-11T02:38:43.757Z`.

| Medida | Humo | Carga |
| --- | --- | --- |
| Maximo de usuarios virtuales observado | 1 | 10 |
| Peticiones HTTP, incluido el login | 49 | 1843 |
| Vueltas completas a los seis modulos | 8 | 307 |
| Peticiones HTTP fallidas | 0 % | 0 % |
| Comprobaciones correctas | 98 de 98 | 3686 de 3686 |
| Tiempo medio global | 59.87 ms | 64.38 ms |
| Percentil 95 global | 61.64 ms | 158.16 ms |
| Tiempo maximo global | 323.96 ms | 404.77 ms |
| Peticiones por segundo, promedio de toda la ejecucion | 4.47 | 30.40 |
| Limites aprobados | 8 de 8 | 8 de 8 |

Las metricas globales incluyen el unico login de preparacion. La tasa de
peticiones es el promedio del ensayo completo, no una capacidad maxima.

| Modulo | Tiempo medio en carga | Percentil 95 en carga | Limite |
| --- | --- | --- | --- |
| Lugares | 62.10 ms | 154.98 ms | Menor a 1000 ms |
| Tradiciones | 59.72 ms | 69.87 ms | Menor a 1000 ms |
| Rutas | 70.43 ms | 164.94 ms | Menor a 1000 ms |
| Eventos | 63.08 ms | 75.14 ms | Menor a 1000 ms |
| Reservas | 64.45 ms | 155.92 ms | Menor a 1000 ms |
| Resenas | 65.44 ms | 160.87 ms | Menor a 1000 ms |

Analisis: con esta carga y estos datos no se detectaron errores HTTP ni
respuestas con formato incorrecto. Rutas tuvo el percentil 95 mas alto de los
seis modulos (164.94 ms), todavia debajo del limite. No hay evidencia en esta
medicion para afirmar que haga falta optimizar un modulo concreto.

Datos activos al ejecutar: 3 lugares, 3 tradiciones, 1 ruta, 4 eventos,
1 reserva y 0 resenas. La consulta de resenas devuelve una lista vacia, lo
que reduce el trabajo de ese modulo. Los conteos totales, incluyendo
inactivos, se conservaron iguales antes y despues: 4 lugares, 4 tradiciones,
2 rutas, 4 paradas, 5 eventos, 3 reservas y 2 resenas.

Problemas encontrados al preparar la prueba:
- k6 no estaba instalado. Se dejo el ejecutable local y el script tambien
  acepta una instalacion disponible en PATH.
- El objeto de resumen de k6 incluye `setup_data`, que contiene el JWT de
  preparacion. Se excluyo ese campo del archivo; solo se exportan metricas,
  estado de ejecucion y comprobaciones. Se verificaron los dos JSON antes
  de entregarlos para confirmar que no incluyen claves ni tokens.

La tasa de fallos HTTP esta en `http_req_failed.values.rate`. Los campos
`passes` y `fails` de esa metrica cuentan muestras verdaderas y falsas de
la condicion de error; `fails` no es el numero de respuestas HTTP fallidas.

Siguiente paso de rendimiento: repetir con mas datos, resenas activas y
cuentas distintas, y luego agregar un escenario de escrituras con limpieza
de datos. Eso ampliaria el alcance de esta primera medicion de consultas.

## Referencias tecnicas

- [Instalacion de k6](https://grafana.com/docs/k6/latest/set-up/install-k6/)
- [Limites de aprobacion](https://grafana.com/docs/k6/latest/using-k6/thresholds/)
- [Variables de entorno](https://grafana.com/docs/k6/latest/using-k6/environment-variables/)
- [Resumen personalizado](https://grafana.com/docs/k6/latest/results-output/end-of-test/custom-summary/)
