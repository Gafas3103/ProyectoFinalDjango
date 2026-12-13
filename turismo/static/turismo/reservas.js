// Pantalla de reservas: usa las funciones de comun.js (sesion, login y peticion)
// datos
let eventos = [];
let reservas = [];
let editando = null;
const formulario = document.getElementById('form-reserva');

// al cerrar sesion se borra lo que se veia
function limpiarPantalla() {
    eventos = [];
    reservas = [];
    limpiarFormulario();
    document.getElementById('ver-canceladas').checked = false;
    document.getElementById('lista').replaceChildren();
}

// consultas
// ** Por peticion a la API traemos los datos que muestra esta pantalla
async function cargarDatos() {
    [eventos, reservas] = await Promise.all([
        peticion('/api/eventos/'),
        peticion('/api/reservas/?incluir_canceladas=1')
    ]);
    llenarEventos(document.getElementById('evento').value);
    mostrarReservas();
    mostrarTotal();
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

// ** Guardar: POST si es nuevo; PUT o PATCH si se esta editando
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
        await recargar();
        mostrarMensaje(actualizando ? 'La reserva fue actualizada.' : 'La reserva fue confirmada.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

// ** Eliminar: DELETE a la API; es borrado logico, el registro se conserva
async function cancelarReserva(id) {
    const reserva = reservas.find(item => item.id === id);
    if (!confirm('¿Cancelar tu reserva de "' + reserva.evento_nombre + '"? Se liberarán sus cupos.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/reservas/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        await recargar();
        mostrarMensaje('Reserva cancelada. Sus cupos quedaron libres.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('evento').addEventListener('change', mostrarTotal);
document.getElementById('cantidad').addEventListener('input', mostrarTotal);
document.getElementById('ver-canceladas').addEventListener('change', mostrarReservas);
document.getElementById('cancelar-edicion').addEventListener('click', limpiarFormulario);

// inicio
iniciar();
