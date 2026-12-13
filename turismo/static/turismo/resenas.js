// Pantalla de resenas: usa las funciones de comun.js (sesion, login y peticion)
// datos
let eventos = [];
let reservas = [];
let resenas = [];
let editando = null;
const formulario = document.getElementById('form-resena');

// al cerrar sesion se borra lo que se veia
function limpiarPantalla() {
    eventos = [];
    reservas = [];
    resenas = [];
    limpiarFormulario();
    document.getElementById('solo-mias').checked = false;
    document.getElementById('lista').replaceChildren();
}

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

// ** Por peticion a la API traemos los datos que muestra esta pantalla
async function cargarDatos() {
    [eventos, reservas, resenas] = await Promise.all([
        peticion('/api/eventos/'),
        peticion('/api/reservas/'),
        peticion('/api/resenas/')
    ]);
    llenarFiltro(document.getElementById('filtro-evento').value);
    llenarReservas(document.getElementById('reserva').value);
    mostrarResenas();
}

function estrellas(valor) {
    return '★'.repeat(valor) + '☆'.repeat(5 - valor);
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

// ** Guardar: POST si es nuevo; PUT o PATCH si se esta editando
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
        await recargar();
        mostrarMensaje(actualizando ? 'La reseña fue actualizada.' : 'Gracias, tu reseña fue publicada.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

// ** Eliminar: DELETE a la API; es borrado logico, el registro se conserva
async function eliminarResena(id) {
    const resena = resenas.find(item => item.id === id);
    if (!confirm('¿Eliminar la reseña de "' + resena.evento_nombre + '"? Dejará de mostrarse.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/resenas/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        await recargar();
        mostrarMensaje('La reseña fue eliminada.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('comentario').addEventListener('input', mostrarContador);
document.getElementById('filtro-evento').addEventListener('change', mostrarResenas);
document.getElementById('solo-mias').addEventListener('change', mostrarResenas);
document.getElementById('cancelar-edicion').addEventListener('click', limpiarFormulario);

// inicio
iniciar();
