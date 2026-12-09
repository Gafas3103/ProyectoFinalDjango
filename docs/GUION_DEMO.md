# Guion de la presentación del avance (5 a 6 minutos)

> Actualizado con el estado de `main` (rutas, eventos y reservas de Alejandro). Antes de presentar: `git fetch origin` y `git merge origin/main`.

Proyecto: **Rutas con Historia**, aplicación web de turismo cultural.
Integrantes: Cristian Serrano, Alejandro Rivera y Palencia Florez.

Este guion está escrito para decirlo con palabras propias. Léelo en voz alta una o dos veces antes de presentar.
Los datos de demostración son ficticios: dilo si te preguntan.

---

## 0. Antes de entrar al salón (5 minutos)

Abre PowerShell en la carpeta del proyecto y deja todo corriendo:

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py cargar_lugares_demo
python manage.py cargar_tradiciones_demo
python manage.py runserver 8001
```

Abre en el navegador `http://127.0.0.1:8001/` y comprueba que sale la pantalla de ingreso.
Ten abierta una segunda terminal con el entorno activado para correr las pruebas.

Plan B si el servidor falla: muestra el código en VS Code y corre `python manage.py test` en la terminal.
Las pruebas no necesitan que el servidor esté encendido.

---

## 1. Qué es el proyecto (40 segundos)

> "Rutas con Historia es una aplicación web de turismo cultural. Sirve para registrar y consultar
> los lugares, tradiciones, rutas, eventos y reservas de una comunidad. Tiene una API REST hecha con Django REST
> Framework, autenticación con JWT, reglas de negocio y pruebas automáticas."

Menciona el alcance final: seis módulos (lugares, tradiciones, rutas, eventos, reservas y reseñas).
Hoy hay **seis módulos terminados** más el login. Si no te da el tiempo, muestra a fondo lugares y tradiciones y recorre rápido rutas, eventos, reservas y reseñas en `/rutas/`, `/eventos/`, `/reservas/` y `/resenas/` (carga los datos con `cargar_rutas_demo` y `cargar_eventos_demo`; para reseñas, `python manage.py cargar_resenas_demo TU_USUARIO` crea un evento ya realizado con una reserva a tu nombre).

---

## 2. Arquitectura (60 segundos)

Muestra en VS Code la carpeta `turismo/` y recorre este camino:

```text
Pantalla → URL → API → Serializer → Servicio → Repositorio → Base de datos
```

> "Separamos el código en capas. La API recibe la petición y responde. El serializer valida el
> formato de los datos. El servicio aplica las reglas del negocio, por ejemplo que no se repita un
> lugar en el mismo municipio. El repositorio es el único que habla con la base de datos."

Por qué importa para la materia:

> "Gracias a esa separación pudimos escribir pruebas unitarias del servicio sin base de datos,
> reemplazando el repositorio por un objeto simulado."

---

## 3. Demostración en el navegador (2 minutos)

Sigue este orden. Cada paso muestra algo distinto.

1. **Login.** Escribe usuario y contraseña. Di: "El login pide un token JWT a `/api/token/`. La pantalla lo guarda solo en la pestaña, y si el token vence intenta renovarlo."
2. **Lugares.** Muestra la lista con los datos de ejemplo.
3. **Crear un lugar.** Llena el formulario y guarda. Aparece el mensaje de éxito y el lugar en la tabla.
4. **Regla de duplicados.** Intenta crear otra vez el mismo lugar con el mismo municipio, escribiéndolo con mayúsculas distintas. Sale el error "Ya existe ese lugar en el municipio, revisa tambien los inactivos." Di: "La comparación ignora mayúsculas y espacios repetidos, y también revisa los registros inactivos."
5. **Validación con expresión regular.** Escribe un nombre con símbolos raros, como `<script>`. El servidor lo rechaza. Di: "El nombre solo admite letras, números y signos comunes, validado con una expresión regular en el modelo."
6. **Editar y desactivar.** Edita un lugar. Luego pulsa Desactivar: desaparece de la lista normal, pero marcando "Mostrar también inactivos" se ve. Di: "Es borrado lógico: el registro no se elimina, solo cambia `activo` a falso."
7. **Tradiciones.** Entra a la segunda pestaña del menú. Crea una tradición asociándola a un lugar: al elegir el lugar, la pantalla rellena sola el municipio. Para mostrar la regla, cambia a mano el municipio por otro distinto y guarda: el servidor responde "La tradicion y el lugar deben pertenecer al mismo municipio."
8. **Regla entre módulos (opcional).** Intenta cambiar el municipio de un lugar que ya tiene tradiciones: el sistema lo impide para no dejar datos inconsistentes.

---

## 4. Pruebas (60 segundos)

Corre en la terminal:

```powershell
python manage.py test
```

Di:

> "Tenemos 166 pruebas de Django aprobadas y una omitida, la de concurrencia de reservas, que solo
> corre en PostgreSQL. Incluyen pruebas de API, unitarias del servicio con repositorio falso y unitarias
> con mocks. Además hay 24 pruebas de JavaScript con Node."

Si hay tiempo, corre solo las unitarias:

```powershell
python manage.py test turismo.test_unitarias
```

Di que además hay una colección de Postman/Thunder con las peticiones de la API.

---

## 5. Lo que falta (40 segundos, dilo con honestidad)

> "Ya están los seis módulos: lugares, tradiciones, rutas, eventos, reservas y reseñas. Falta probar
> con PostgreSQL, que es obligatorio y con el que se ejecutaría la prueba de concurrencia de reservas, y las pruebas funcionales con Selenium o Cypress, las de rendimiento y el análisis
> con SonarQube. También falta el documento del proyecto."

Plan de siguientes pasos (propuesto, ajústalo con el equipo):

| Prioridad | Tarea |
| --- | --- |
| 1 | Conexión y pruebas con PostgreSQL |
| 2 | Ejecutar la prueba de concurrencia de reservas en PostgreSQL |
| 3 | Casos de prueba, defectos y cobertura como evidencia |
| 4 | Selenium o Cypress, rendimiento y SonarQube |
| 5 | Documento PDF en APA 7 |

---

## Preguntas que pueden hacer y cómo responder

**¿Por qué separar en servicio y repositorio?**
Para repartir responsabilidades. Se puede cambiar la base de datos o probar el servicio sin tocar la API.

**¿Qué es JWT?**
Un token firmado que el servidor entrega al iniciar sesión. Se envía en cada petición en el encabezado `Authorization: Bearer ...`. El de acceso dura 30 minutos y el de renovación un día.

**¿Por qué borrado lógico?**
Para conservar el historial y no romper relaciones, por ejemplo tradiciones asociadas a un lugar.

**¿Qué diferencia hay entre prueba unitaria y de integración?**
La unitaria prueba una pieza aislada, con sus dependencias simuladas. La de integración prueba varias capas juntas, como una petición a la API que llega hasta la base de datos.

**¿Qué es un mock?**
Un objeto falso que reemplaza una dependencia real. En nuestras pruebas reemplaza al repositorio.

**¿Por qué 400 y no 500 al repetir un lugar?**
Porque es un error del dato enviado por el cliente. La API captura el `ValueError` del servicio y responde 400 con el mensaje.

**¿Dónde se valida con expresiones regulares?**
En `turismo/models.py`, con `RegexValidator`, en nombre y municipio.

**¿Qué falta para cumplir PostgreSQL?**
Instalarlo, crear la base y el esquema `api_rest`, definir las variables de entorno y correr `migrate` y las pruebas ahí. Está explicado en la guía.

**Si preguntan por los datos:** son ficticios, marcados como ejemplo, y no representan una investigación de campo.
