// Codigo que comparten las seis pantallas: sesion, login y peticiones a la API.
// Cada pantalla define dos funciones propias que este archivo llama:
//   cargarDatos()     -> trae del servidor lo que esa pantalla muestra
//   limpiarPantalla() -> borra lo que se ve al cerrar la sesion
const sesion = 'rutas_historia_sesion';

// ** Mensajes de exito o error arriba de la pantalla
function mostrarMensaje(texto, tipo = 'danger') {
    const mensaje = document.getElementById('mensaje');
    mensaje.textContent = texto;
    mensaje.className = 'alert alert-' + tipo;
    mensaje.hidden = false;
}

function ocultarMensaje() {
    document.getElementById('mensaje').hidden = true;
}

// ** Sesion: los tokens JWT se guardan en sessionStorage (se borran al cerrar el navegador)
function obtenerSesion() {
    try {
        const datos = JSON.parse(sessionStorage.getItem(sesion) || 'null');
        if (datos && typeof datos.access === 'string' && datos.access.trim()
            && typeof datos.refresh === 'string' && datos.refresh.trim()) return datos;
    } catch (error) {
        // si la sesion guardada esta dañada se borra y se vuelve al login
    }
    sessionStorage.removeItem(sesion);
    return null;
}

// muestra el login o el panel del modulo
function mostrarPantalla(ingreso) {
    document.getElementById('entrada').hidden = ingreso;
    document.getElementById('panel').hidden = !ingreso;
    document.getElementById('salir').hidden = !ingreso;
}

function cerrarSesion() {
    sessionStorage.removeItem(sesion);
    limpiarPantalla();
    document.getElementById('form-login').reset();
    ocultarMensaje();
    mostrarPantalla(false);
}

// ** Peticiones a la API
// fetch con un mensaje claro si el servidor esta apagado
async function enviar(ruta, opciones) {
    try {
        return await fetch(ruta, opciones);
    } catch (error) {
        throw new Error('No hay conexión con el servidor. Revisa que Django esté funcionando en el puerto 8001.');
    }
}

async function leerRespuesta(respuesta) {
    try {
        return await respuesta.json();
    } catch (error) {
        throw new Error('El servidor devolvió una respuesta inesperada. Revisa la terminal de Django.');
    }
}

// ** Toda peticion a la API pasa por aqui: envia el token y, si vencio (401), lo renueva una vez
async function peticion(ruta, metodo = 'GET', datos = null, reintentar = true) {
    const actual = obtenerSesion();
    if (!actual) throw new Error('Ingresa a tu cuenta para continuar.');
    const opciones = {
        method: metodo,
        headers: { 'Authorization': 'Bearer ' + actual.access, 'Content-Type': 'application/json' }
    };
    if (datos !== null) opciones.body = JSON.stringify(datos);
    const respuesta = await enviar(ruta, opciones);
    if (respuesta.status === 401) {
        if (reintentar) {
            // token de acceso vencido: se pide uno nuevo con el token de renovacion
            const renovacion = await enviar('/api/token/refresh/', {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ refresh: actual.refresh })
            });
            if (renovacion.ok) {
                const tokens = await leerRespuesta(renovacion);
                sessionStorage.setItem(sesion, JSON.stringify({ ...actual, access: tokens.access }));
                return peticion(ruta, metodo, datos, false);
            }
        }
        cerrarSesion();
        throw new Error('La sesión terminó. Ingresa otra vez.');
    }
    if (respuesta.status === 204) return null; // DELETE correcto: no trae contenido
    const resultado = await leerRespuesta(respuesta);
    if (!respuesta.ok) {
        // errores de validacion del servidor, por ejemplo "municipio: Escribe el municipio..."
        const errores = Object.entries(resultado).map(([campo, valor]) => {
            return (campo === 'detail' ? '' : campo + ': ') + (Array.isArray(valor) ? valor.join(' ') : valor);
        });
        throw new Error(errores.join(' '));
    }
    return resultado;
}

// recarga los datos y deshabilita el boton mientras tanto
async function recargar() {
    const boton = document.getElementById('recargar');
    boton.disabled = true;
    try {
        await cargarDatos();
    } finally {
        boton.disabled = false;
    }
}

// ** Login: POST /api/token/ con usuario y clave; la API responde los tokens access y refresh
document.getElementById('form-login').addEventListener('submit', async (evento) => {
    evento.preventDefault();
    ocultarMensaje();
    const boton = document.getElementById('ingresar');
    boton.disabled = true;
    boton.textContent = 'Ingresando...';
    try {
        const respuesta = await enviar('/api/token/', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username: document.getElementById('usuario').value.trim(),
                password: document.getElementById('clave').value
            })
        });
        if (respuesta.status === 401 || respuesta.status === 400) throw new Error('No se pudo ingresar. Revisa el usuario y la contraseña.');
        if (!respuesta.ok) throw new Error('El servidor no pudo iniciar sesión. Revisa la terminal de Django.');
        sessionStorage.setItem(sesion, JSON.stringify(await leerRespuesta(respuesta)));
        document.getElementById('clave').value = '';
        mostrarPantalla(true);
        await recargar();
    } catch (error) {
        mostrarMensaje(error.message);
    } finally {
        boton.disabled = false;
        boton.textContent = 'Ingresar';
    }
});

// ** Utilidades para las tablas y los textos
// compara sin mayusculas ni tildes: "Bogotá" encuentra "bogota"
function textoBusqueda(texto) {
    return texto.toLocaleLowerCase('es').normalize('NFD').replace(/[̀-ͯ]/g, '');
}

function mismoTexto(a, b) {
    return a.trim().replace(/\s+/g, ' ').toLocaleLowerCase('es') === b.trim().replace(/\s+/g, ' ').toLocaleLowerCase('es');
}

function formatoFecha(texto) {
    return new Date(texto).toLocaleString('es-CO', {
        timeZone: 'America/Bogota', dateStyle: 'medium', timeStyle: 'short'
    });
}

function formatoPrecio(valor) {
    return Number(valor) === 0 ? 'Entrada libre' : Number(valor).toLocaleString('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 });
}

function agregarCelda(fila, texto) {
    const celda = document.createElement('td');
    celda.textContent = texto;
    fila.appendChild(celda);
    return celda;
}

function agregarBoton(contenedor, texto, clase, accion, etiqueta = '') {
    const boton = document.createElement('button');
    boton.type = 'button';
    boton.textContent = texto;
    boton.className = 'btn btn-sm ' + clase;
    if (etiqueta) boton.setAttribute('aria-label', etiqueta);
    boton.addEventListener('click', accion);
    contenedor.appendChild(boton);
}

// botones que estan en todas las pantallas
document.getElementById('salir').addEventListener('click', cerrarSesion);
document.getElementById('recargar').addEventListener('click', async () => {
    try { ocultarMensaje(); await recargar(); }
    catch (error) { mostrarMensaje(error.message); }
});

// ** Al abrir la pagina: si ya hay sesion se muestra el panel y se cargan los datos
function iniciar() {
    const ingreso = Boolean(obtenerSesion());
    mostrarPantalla(ingreso);
    if (ingreso) recargar().catch(error => mostrarMensaje(error.message));
}
