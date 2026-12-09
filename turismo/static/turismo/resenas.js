// datos
let eventos = [];
let reservas = [];
let resenas = [];
let editando = null;
const sesion = 'rutas_historia_sesion';
const formulario = document.getElementById('form-resena');

// mensajes
function mostrarMensaje(texto, tipo = 'danger') {
    const mensaje = document.getElementById('mensaje');
    mensaje.textContent = texto;
    mensaje.className = 'alert alert-' + tipo;
    mensaje.hidden = false;
}

function ocultarMensaje() {
    document.getElementById('mensaje').hidden = true;
}

function obtenerSesion() {
    try {
        const datos = JSON.parse(sessionStorage.getItem(sesion) || 'null');
        if (datos && typeof datos.access === 'string' && datos.access.trim()
            && typeof datos.refresh === 'string' && datos.refresh.trim()) return datos;
    } catch (error) {
        // se limpia una sesion que no se puede leer
    }
    sessionStorage.removeItem(sesion);
    return null;
}

function mostrarPantalla(ingreso) {
    document.getElementById('entrada').hidden = ingreso;
    document.getElementById('panel').hidden = !ingreso;
    document.getElementById('salir').hidden = !ingreso;
}

function cerrarSesion() {
    sessionStorage.removeItem(sesion);
    eventos = [];
    reservas = [];
    resenas = [];
    limpiarFormulario();
    document.getElementById('form-login').reset();
    document.getElementById('solo-mias').checked = false;
    document.getElementById('lista').replaceChildren();
    ocultarMensaje();
    mostrarPantalla(false);
}

// peticiones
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
    if (respuesta.status === 204) return null;
    const resultado = await leerRespuesta(respuesta);
    if (!respuesta.ok) {
        const errores = Object.entries(resultado).map(([campo, valor]) => {
            return (campo === 'detail' ? '' : campo + ': ') + (Array.isArray(valor) ? valor.join(' ') : valor);
        });
        throw new Error(errores.join(' '));
    }
    return resultado;
}

// login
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
        await cargarTodo();
    } catch (error) {
        mostrarMensaje(error.message === 'Failed to fetch' ? 'No hay conexión con el servidor.' : error.message);
    } finally {
        boton.disabled = false;
        boton.textContent = 'Ingresar';
    }
});

// consultas
// el id de la persona viene en el token; el servidor valida igual cada reseña
function idUsuario() {
    try {
        const carga = obtenerSesion().access.split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
        return Number(JSON.parse(atob(carga)).user_id);
    } catch (error) {
        return null;
    }
}

async function cargarTodo() {
    const boton = document.getElementById('recargar');
    boton.disabled = true;
    try {
        [eventos, reservas, resenas] = await Promise.all([
            peticion('/api/eventos/'),
            peticion('/api/reservas/'),
            peticion('/api/resenas/')
        ]);
        llenarFiltro(document.getElementById('filtro-evento').value);
        llenarReservas(document.getElementById('reserva').value);
        mostrarResenas();
    } finally {
        boton.disabled = false;
    }
}

function formatoFecha(texto) {
    return new Date(texto).toLocaleString('es-CO', {
        timeZone: 'America/Bogota', dateStyle: 'medium', timeStyle: 'short'
    });
}

function estrellas(valor) {
    return '★'.repeat(valor) + '☆'.repeat(5 - valor);
}

function agregarCelda(fila, texto) {
    const celda = document.createElement('td');
    celda.textContent = texto;
    fila.appendChild(celda);
    return celda;
}

function agregarBoton(contenedor, texto, clase, accion) {
    const boton = document.createElement('button');
    boton.type = 'button';
    boton.textContent = texto;
    boton.className = 'btn btn-sm ' + clase;
    boton.addEventListener('click', accion);
    contenedor.appendChild(boton);
}

function agregarOpcion(selector, valor, texto) {
    const opcion = document.createElement('option');
    opcion.value = valor;
    opcion.textContent = texto;
    selector.appendChild(opcion);
}

function llenarFiltro(seleccionado = '') {
    const selector = document.getElementById('filtro-evento');
    selector.replaceChildren();
    agregarOpcion(selector, '', 'Todos los eventos');
    for (const evento of eventos) agregarOpcion(selector, evento.id, evento.nombre);
    selector.value = seleccionado;
}

// reservas que ya pueden reseñarse: propias, confirmadas, de eventos realizados y sin reseña vigente
function reservasDisponibles() {
    const yo = idUsuario();
    const ahora = new Date();
    return reservas.filter(reserva => reserva.activo && reserva.usuario === yo && new Date(reserva.evento_fecha) <= ahora
        && !resenas.some(resena => resena.activo && resena.reserva === reserva.id));
}

function llenarReservas(seleccionada = '') {
    const selector = document.getElementById('reserva');
    selector.replaceChildren();
    agregarOpcion(selector, '', 'Selecciona un evento');
    for (const reserva of reservasDisponibles()) {
        agregarOpcion(selector, reserva.id, reserva.evento_nombre + ' · ' + formatoFecha(reserva.evento_fecha));
    }
    // al editar se muestra la reserva de la reseña aunque ya no esté disponible
    if (editando !== null) {
        const resena = resenas.find(item => item.id === editando);
        if (resena && !Array.from(selector.options).some(opcion => opcion.value === String(resena.reserva))) {
            agregarOpcion(selector, resena.reserva, resena.evento_nombre);
        }
    }
    selector.value = seleccionada;
}

function mostrarResenas() {
    const lista = document.getElementById('lista');
    lista.replaceChildren();
    const evento = document.getElementById('filtro-evento').value;
    const soloMias = document.getElementById('solo-mias').checked;
    const yo = idUsuario();
    const filtradas = resenas.filter(resena => (!evento || String(resena.evento) === evento) && (!soloMias || resena.usuario === yo));
    const promedio = filtradas.length ? filtradas.reduce((total, resena) => total + resena.calificacion, 0) / filtradas.length : 0;
    document.getElementById('resumen').textContent = resenas.length + (resenas.length === 1 ? ' reseña publicada' : ' reseñas publicadas');
    document.getElementById('cantidad-resenas').textContent = filtradas.length
        ? filtradas.length + (filtradas.length === 1 ? ' resultado' : ' resultados') + ' · Promedio ' + promedio.toFixed(1).replace('.', ',') + ' de 5'
        : '0 resultados';
    document.getElementById('vacio').hidden = filtradas.length > 0;
    for (const resena of filtradas) {
        const fila = document.createElement('tr');
        const nombre = agregarCelda(fila, resena.evento_nombre);
        const detalle = document.createElement('small');
        detalle.className = 'd-block text-secondary mt-1';
        detalle.textContent = resena.usuario_nombre + ' · ' + formatoFecha(resena.creada);
        nombre.appendChild(detalle);
        const nota = agregarCelda(fila, estrellas(resena.calificacion));
        nota.setAttribute('aria-label', resena.calificacion + ' de 5');
        agregarCelda(fila, resena.comentario);
        const acciones = agregarCelda(fila, '');
        const botones = document.createElement('div');
        botones.className = 'acciones';
        acciones.appendChild(botones);
        if (resena.puede_editar) {
            agregarBoton(botones, 'Editar', 'btn-outline-primary', () => editarResena(resena.id));
            agregarBoton(botones, 'Eliminar', 'btn-outline-danger', () => eliminarResena(resena.id));
        }
        lista.appendChild(fila);
    }
}

// formulario
function mostrarContador() {
    document.getElementById('contador').textContent = String(document.getElementById('comentario').value.length);
}

function limpiarFormulario() {
    editando = null;
    document.getElementById('form-resena').reset();
    document.getElementById('reserva').disabled = false;
    llenarReservas();
    mostrarContador();
    document.getElementById('titulo-form').textContent = 'Escribir una reseña';
    document.getElementById('guardar').textContent = 'Publicar reseña';
    document.getElementById('cancelar-edicion').hidden = true;
}

function editarResena(id) {
    const resena = resenas.find(item => item.id === id);
    editando = id;
    llenarReservas(String(resena.reserva));
    document.getElementById('reserva').disabled = true;
    document.getElementById('calificacion').value = String(resena.calificacion);
    document.getElementById('comentario').value = resena.comentario;
    mostrarContador();
    document.getElementById('titulo-form').textContent = 'Editar reseña';
    document.getElementById('guardar').textContent = 'Guardar cambios';
    document.getElementById('cancelar-edicion').hidden = false;
    document.getElementById('comentario').focus();
}

formulario.addEventListener('submit', async (evento) => {
    evento.preventDefault();
    ocultarMensaje();
    const boton = document.getElementById('guardar');
    boton.disabled = true;
    const datos = {
        calificacion: Number(document.getElementById('calificacion').value),
        comentario: document.getElementById('comentario').value.trim()
    };
    const actualizando = editando !== null;
    try {
        if (actualizando) await peticion('/api/resenas/' + editando + '/', 'PATCH', datos);
        else await peticion('/api/resenas/', 'POST', { reserva: Number(document.getElementById('reserva').value), ...datos });
        limpiarFormulario();
        await cargarTodo();
        mostrarMensaje(actualizando ? 'La reseña fue actualizada.' : 'Gracias, tu reseña fue publicada.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

async function eliminarResena(id) {
    const resena = resenas.find(item => item.id === id);
    if (!confirm('¿Eliminar la reseña de "' + resena.evento_nombre + '"? Dejará de mostrarse.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/resenas/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        await cargarTodo();
        mostrarMensaje('La reseña fue eliminada.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('comentario').addEventListener('input', mostrarContador);
document.getElementById('filtro-evento').addEventListener('change', mostrarResenas);
document.getElementById('solo-mias').addEventListener('change', mostrarResenas);
document.getElementById('salir').addEventListener('click', cerrarSesion);
document.getElementById('cancelar-edicion').addEventListener('click', limpiarFormulario);
document.getElementById('recargar').addEventListener('click', async () => {
    try { ocultarMensaje(); await cargarTodo(); }
    catch (error) { mostrarMensaje(error.message); }
});

// inicio
mostrarPantalla(Boolean(obtenerSesion()));
if (obtenerSesion()) cargarTodo().catch(error => mostrarMensaje(error.message));
