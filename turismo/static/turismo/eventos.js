// Pantalla de eventos: usa las funciones de comun.js (sesion, login y peticion)
// datos
let eventos = [];
let sitios = [];
let editando = null;
let tradiciones = [];
const formulario = document.getElementById('form-evento');

// al cerrar sesion se borra lo que se veia
function limpiarPantalla() {
    eventos = [];
    tradiciones = [];
    sitios = [];
    limpiarFormulario();
    document.getElementById('buscar').value = '';
    document.getElementById('ver-inactivos').checked = false;
    document.getElementById('detalle').hidden = true;
    document.getElementById('lista').replaceChildren();
}

// consultas
// ** Por peticion a la API traemos los datos que muestra esta pantalla
async function cargarDatos() {
    [eventos, sitios, tradiciones] = await Promise.all([
        peticion('/api/eventos/?incluir_inactivos=1'),
        peticion('/api/lugares/?incluir_inactivos=1'),
        peticion('/api/tradiciones/?incluir_inactivas=1')
    ]);
    llenarLugares(document.getElementById('lugar').value);
    llenarTradiciones(document.getElementById('tradicion').value);
    mostrarEventos();
}

function estadoEvento(evento) {
    if (!evento.activo) return ['Inactivo', ' inactivo'];
    return evento.realizado ? ['Realizado', ' realizado'] : ['Programado', ''];
}

function mostrarEventos() {
    const lista = document.getElementById('lista');
    lista.replaceChildren();
    const buscar = textoBusqueda(document.getElementById('buscar').value.trim());
    const incluir = document.getElementById('ver-inactivos').checked;
    const filtrados = eventos.filter(evento => {
        return (incluir || evento.activo) && textoBusqueda(evento.nombre + ' ' + evento.lugar_nombre).includes(buscar);
    });
    const proximos = eventos.filter(evento => evento.activo && !evento.realizado).length;
    const disponibles = eventos.filter(evento => evento.activo && !evento.realizado)
        .reduce((total, evento) => total + evento.cupos_disponibles, 0);
    document.getElementById('resumen').textContent = proximos + (proximos === 1 ? ' evento próximo' : ' eventos próximos')
        + ' · ' + disponibles + (disponibles === 1 ? ' cupo disponible' : ' cupos disponibles');
    document.getElementById('cantidad').textContent = filtrados.length + ' resultados';
    document.getElementById('vacio').hidden = filtrados.length > 0;
    document.getElementById('vacio').textContent = eventos.length === 0
        ? 'Aún no hay eventos. Programa el primero con el formulario.'
        : 'No hay eventos que coincidan con esta búsqueda.';
    for (const evento of filtrados) {
        const fila = document.createElement('tr');
        const nombre = agregarCelda(fila, evento.nombre);
        const fecha = document.createElement('small');
        fecha.className = 'd-block text-secondary mt-1';
        fecha.textContent = formatoFecha(evento.fecha_hora) + ' · ' + evento.cupos_disponibles + '/' + evento.cupos_totales + ' cupos';
        nombre.appendChild(fecha);
        agregarCelda(fila, evento.lugar_nombre);
        const [texto, clase] = estadoEvento(evento);
        const estado = document.createElement('span');
        estado.className = 'estado' + clase;
        estado.textContent = texto;
        agregarCelda(fila, '').appendChild(estado);
        const acciones = agregarCelda(fila, '');
        const botones = document.createElement('div');
        botones.className = 'acciones';
        acciones.appendChild(botones);
        agregarBoton(botones, 'Ver', 'btn-outline-secondary', () => verEvento(evento.id));
        if (evento.activo) {
            agregarBoton(botones, 'Editar', 'btn-outline-primary', () => editarEvento(evento.id));
            agregarBoton(botones, 'Desactivar', 'btn-outline-danger', () => desactivarEvento(evento.id));
        }
        lista.appendChild(fila);
    }
}

async function verEvento(id) {
    try {
        ocultarMensaje();
        const evento = await peticion('/api/eventos/' + id + '/');
        document.getElementById('detalle-titulo').textContent = evento.nombre;
        document.getElementById('detalle-fecha').textContent = formatoFecha(evento.fecha_hora) + ' · ' + formatoPrecio(evento.precio);
        document.getElementById('detalle-lugar').textContent = 'Lugar: ' + evento.lugar_nombre;
        document.getElementById('detalle-tradicion').textContent = 'Tradición: ' + (evento.tradicion_nombre || 'Sin tradición relacionada');
        document.getElementById('detalle-cupos').textContent = evento.cupos_disponibles + ' de ' + evento.cupos_totales + ' cupos disponibles';
        document.getElementById('detalle-barra').style.width = Math.round(evento.cupos_ocupados / evento.cupos_totales * 100) + '%';
        document.getElementById('detalle-descripcion').textContent = evento.descripcion;
        document.getElementById('detalle').hidden = false;
        document.getElementById('detalle').scrollIntoView({ block: 'nearest' });
    } catch (error) { mostrarMensaje(error.message); }
}

// selectores del formulario
function llenarLugares(seleccionado = '') {
    const selector = document.getElementById('lugar');
    selector.replaceChildren();
    const ninguno = document.createElement('option');
    ninguno.value = '';
    ninguno.textContent = 'Selecciona un lugar';
    selector.appendChild(ninguno);
    for (const sitio of sitios) {
        if (!sitio.activo && String(sitio.id) !== String(seleccionado)) continue;
        const opcion = document.createElement('option');
        opcion.value = sitio.id;
        opcion.textContent = sitio.nombre + ' · ' + sitio.municipio + (sitio.activo ? '' : ' (inactivo)');
        selector.appendChild(opcion);
    }
    selector.value = seleccionado;
}

function llenarTradiciones(seleccionada = '') {
    const selector = document.getElementById('tradicion');
    const sitio = sitios.find(item => String(item.id) === document.getElementById('lugar').value);
    selector.replaceChildren();
    const ninguna = document.createElement('option');
    ninguna.value = '';
    ninguna.textContent = 'Sin tradición relacionada';
    selector.appendChild(ninguna);
    for (const tradicion of tradiciones) {
        if (!tradicion.activo && String(tradicion.id) !== String(seleccionada)) continue;
        if (!sitio || !mismoTexto(tradicion.municipio, sitio.municipio)) continue;
        const opcion = document.createElement('option');
        opcion.value = tradicion.id;
        opcion.textContent = tradicion.nombre + (tradicion.activo ? '' : ' (inactiva)');
        selector.appendChild(opcion);
    }
    selector.value = seleccionada;
}

// formulario
function limpiarFormulario() {
    editando = null;
    formulario.reset();
    llenarLugares();
    llenarTradiciones();
    document.getElementById('titulo-form').textContent = 'Programar un evento';
    document.getElementById('guardar').textContent = 'Guardar evento';
    document.getElementById('cancelar').hidden = true;
}

async function editarEvento(id) {
    try {
        ocultarMensaje();
        const evento = await peticion('/api/eventos/' + id + '/');
        if (!evento.activo) throw new Error('El evento está inactivo y no se puede editar.');
        editando = id;
        document.getElementById('nombre').value = evento.nombre;
        document.getElementById('descripcion').value = evento.descripcion;
        document.getElementById('cupos').value = evento.cupos_totales;
        document.getElementById('precio').value = evento.precio;
        document.getElementById('fecha').value = evento.fecha_hora.slice(0, 16);
        llenarLugares(String(evento.lugar));
        llenarTradiciones(evento.tradicion === null ? '' : String(evento.tradicion));
        document.getElementById('titulo-form').textContent = 'Editar evento';
        document.getElementById('guardar').textContent = 'Guardar cambios';
        document.getElementById('cancelar').hidden = false;
        document.getElementById('nombre').focus();
    } catch (error) { mostrarMensaje(error.message); }
}

// ** Guardar: POST si es nuevo; PUT o PATCH si se esta editando
formulario.addEventListener('submit', async (evento) => {
    evento.preventDefault();
    ocultarMensaje();
    const boton = document.getElementById('guardar');
    boton.disabled = true;
    const tradicion = document.getElementById('tradicion').value;
    const datos = {
        nombre: document.getElementById('nombre').value.trim(),
        descripcion: document.getElementById('descripcion').value.trim(),
        lugar: Number(document.getElementById('lugar').value),
        tradicion: tradicion ? Number(tradicion) : null,
        fecha_hora: document.getElementById('fecha').value,
        cupos_totales: Number(document.getElementById('cupos').value),
        precio: document.getElementById('precio').value
    };
    const actualizando = editando !== null;
    try {
        const ruta = actualizando ? '/api/eventos/' + editando + '/' : '/api/eventos/';
        await peticion(ruta, actualizando ? 'PUT' : 'POST', datos);
        limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await recargar();
        mostrarMensaje(actualizando ? 'Los cambios fueron guardados.' : 'El evento fue programado.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

// ** Eliminar: DELETE a la API; es borrado logico, el registro se conserva
async function desactivarEvento(id) {
    const evento = eventos.find(item => item.id === id);
    if (!confirm('¿Desactivar "' + evento.nombre + '"? Su información se conservará.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/eventos/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await recargar();
        mostrarMensaje('Evento desactivado. Puedes verlo marcando "Mostrar también inactivos".', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('lugar').addEventListener('change', () => llenarTradiciones());
document.getElementById('buscar').addEventListener('input', mostrarEventos);
document.getElementById('ver-inactivos').addEventListener('change', mostrarEventos);
document.getElementById('cancelar').addEventListener('click', limpiarFormulario);
document.getElementById('cerrar-detalle').addEventListener('click', () => document.getElementById('detalle').hidden = true);

// inicio
iniciar();
