// datos
let eventos = [];
let reservas = [];
let editando = null;
const sesion = 'rutas_historia_sesion';
const formulario = document.getElementById('form-reserva');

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
    limpiarFormulario();
    document.getElementById('form-login').reset();
    document.getElementById('ver-canceladas').checked = false;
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
async function cargarTodo() {
    const boton = document.getElementById('recargar');
    boton.disabled = true;
    try {
        [eventos, reservas] = await Promise.all([
            peticion('/api/eventos/'),
            peticion('/api/reservas/?incluir_canceladas=1')
        ]);
        llenarEventos(document.getElementById('evento').value);
        mostrarReservas();
        mostrarTotal();
    } finally {
        boton.disabled = false;
    }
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

function agregarBoton(contenedor, texto, clase, accion) {
    const boton = document.createElement('button');
    boton.type = 'button';
    boton.textContent = texto;
    boton.className = 'btn btn-sm ' + clase;
    boton.addEventListener('click', accion);
    contenedor.appendChild(boton);
}

function llenarEventos(seleccionado = '') {
    const selector = document.getElementById('evento');
    selector.replaceChildren();
    const ninguno = document.createElement('option');
    ninguno.value = '';
    ninguno.textContent = 'Selecciona un evento';
    selector.appendChild(ninguno);
    for (const evento of eventos) {
        if (evento.realizado) continue;
        const propia = reservas.find(reserva => reserva.activo && reserva.evento === evento.id);
        const opcion = document.createElement('option');
        opcion.value = evento.id;
        const agotado = evento.cupos_disponibles === 0 && !propia;
        opcion.disabled = agotado || (Boolean(propia) && editando === null);
        opcion.textContent = evento.nombre + ' · ' + formatoFecha(evento.fecha_hora) + ' · '
            + (agotado ? 'agotado' : evento.cupos_disponibles + (evento.cupos_disponibles === 1 ? ' cupo' : ' cupos')) + (propia ? ' (ya reservado)' : '');
        selector.appendChild(opcion);
    }
    selector.value = seleccionado;
}

function mostrarTotal() {
    const evento = eventos.find(item => String(item.id) === document.getElementById('evento').value);
    const cantidad = Number(document.getElementById('cantidad').value) || 0;
    document.getElementById('total').textContent = evento
        ? 'Total: ' + (Number(evento.precio) === 0 ? 'entrada libre' : formatoPrecio(Number(evento.precio) * cantidad))
        : '';
}

function mostrarReservas() {
    const lista = document.getElementById('lista');
    lista.replaceChildren();
    const incluir = document.getElementById('ver-canceladas').checked;
    const filtradas = reservas.filter(reserva => incluir || reserva.activo);
    const confirmadas = reservas.filter(reserva => reserva.activo);
    const cupos = confirmadas.reduce((total, reserva) => total + reserva.cantidad, 0);
    document.getElementById('resumen').textContent = confirmadas.length + (confirmadas.length === 1 ? ' reserva confirmada' : ' reservas confirmadas')
        + ' · ' + cupos + (cupos === 1 ? ' cupo' : ' cupos');
    document.getElementById('cantidad-reservas').textContent = filtradas.length + ' resultados';
    document.getElementById('vacio').hidden = filtradas.length > 0;
    for (const reserva of filtradas) {
        const fila = document.createElement('tr');
        const nombre = agregarCelda(fila, reserva.evento_nombre);
        const detalle = document.createElement('small');
        detalle.className = 'd-block text-secondary mt-1';
        detalle.textContent = formatoFecha(reserva.evento_fecha) + ' · ' + reserva.usuario_nombre;
        nombre.appendChild(detalle);
        const cantidad = agregarCelda(fila, String(reserva.cantidad));
        const total = document.createElement('small');
        total.className = 'd-block text-secondary mt-1';
        total.textContent = Number(reserva.total) === 0 ? 'Entrada libre' : formatoPrecio(reserva.total);
        cantidad.appendChild(total);
        const estado = document.createElement('span');
        estado.className = 'estado' + (reserva.activo ? '' : ' inactivo');
        estado.textContent = reserva.activo ? 'Confirmada' : 'Cancelada';
        agregarCelda(fila, '').appendChild(estado);
        const acciones = agregarCelda(fila, '');
        const botones = document.createElement('div');
        botones.className = 'acciones';
        acciones.appendChild(botones);
        const futura = new Date(reserva.evento_fecha) > new Date();
        if (reserva.activo && futura) {
            agregarBoton(botones, 'Cambiar cupos', 'btn-outline-primary', () => editarReserva(reserva.id));
            agregarBoton(botones, 'Cancelar', 'btn-outline-danger', () => cancelarReserva(reserva.id));
        }
        lista.appendChild(fila);
    }
}

// formulario
function limpiarFormulario() {
    editando = null;
    document.getElementById('form-reserva').reset();
    document.getElementById('evento').disabled = false;
    llenarEventos();
    mostrarTotal();
    document.getElementById('titulo-form').textContent = 'Reservar cupos';
    document.getElementById('guardar').textContent = 'Confirmar reserva';
    document.getElementById('cancelar-edicion').hidden = true;
}

function editarReserva(id) {
    const reserva = reservas.find(item => item.id === id);
    editando = id;
    llenarEventos(String(reserva.evento));
    document.getElementById('evento').disabled = true;
    document.getElementById('cantidad').value = reserva.cantidad;
    mostrarTotal();
    document.getElementById('titulo-form').textContent = 'Cambiar cupos';
    document.getElementById('guardar').textContent = 'Guardar cambios';
    document.getElementById('cancelar-edicion').hidden = false;
    document.getElementById('cantidad').focus();
}

formulario.addEventListener('submit', async (evento) => {
    evento.preventDefault();
    ocultarMensaje();
    const boton = document.getElementById('guardar');
    boton.disabled = true;
    const cantidad = Number(document.getElementById('cantidad').value);
    const actualizando = editando !== null;
    try {
        if (actualizando) await peticion('/api/reservas/' + editando + '/', 'PATCH', { cantidad });
        else await peticion('/api/reservas/', 'POST', { evento: Number(document.getElementById('evento').value), cantidad });
        limpiarFormulario();
        await cargarTodo();
        mostrarMensaje(actualizando ? 'La reserva fue actualizada.' : 'La reserva fue confirmada.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

async function cancelarReserva(id) {
    const reserva = reservas.find(item => item.id === id);
    if (!confirm('¿Cancelar tu reserva de "' + reserva.evento_nombre + '"? Se liberarán sus cupos.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/reservas/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        await cargarTodo();
        mostrarMensaje('Reserva cancelada. Sus cupos quedaron libres.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('evento').addEventListener('change', mostrarTotal);
document.getElementById('cantidad').addEventListener('input', mostrarTotal);
document.getElementById('salir').addEventListener('click', cerrarSesion);
document.getElementById('ver-canceladas').addEventListener('change', mostrarReservas);
document.getElementById('cancelar-edicion').addEventListener('click', limpiarFormulario);
document.getElementById('recargar').addEventListener('click', async () => {
    try { ocultarMensaje(); await cargarTodo(); }
    catch (error) { mostrarMensaje(error.message); }
});

// inicio
mostrarPantalla(Boolean(obtenerSesion()));
if (obtenerSesion()) cargarTodo().catch(error => mostrarMensaje(error.message));
