// Pantalla de tradiciones: usa las funciones de comun.js (sesion, login y peticion)
// datos
let tradiciones = [];
let sitios = [];
let editando = null;
const formulario = document.getElementById('form-tradicion');

// al cerrar sesion se borra lo que se veia
function limpiarPantalla() {
    tradiciones = [];
    sitios = [];
    limpiarFormulario();
    document.getElementById('buscar').value = '';
    document.getElementById('ver-inactivas').checked = false;
    document.getElementById('detalle').hidden = true;
    document.getElementById('lista').replaceChildren();
}

// consultas
// ** Por peticion a la API traemos los datos que muestra esta pantalla
async function cargarDatos() {
    const seleccionado = document.getElementById('lugar').value;
    [tradiciones, sitios] = await Promise.all([
        peticion('/api/tradiciones/?incluir_inactivas=1'),
        peticion('/api/lugares/?incluir_inactivos=1')
    ]);
    llenarLugares(seleccionado);
    mostrarTradiciones();
}

function llenarLugares(seleccionado = '') {
    const selector = document.getElementById('lugar');
    selector.replaceChildren();
    const ninguno = document.createElement('option');
    ninguno.value = '';
    ninguno.textContent = 'Sin lugar asociado';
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

function mostrarTradiciones() {
    const lista = document.getElementById('lista');
    lista.replaceChildren();
    const buscar = textoBusqueda(document.getElementById('buscar').value.trim());
    const incluir = document.getElementById('ver-inactivas').checked;
    const filtrados = tradiciones.filter(tradicion => {
        return (incluir || tradicion.activo) && textoBusqueda(tradicion.nombre + ' ' + tradicion.municipio + ' ' + tradicion.tipo_nombre).includes(buscar);
    });
    const activos = tradiciones.filter(tradicion => tradicion.activo).length;
    const inactivas = tradiciones.length - activos;
    document.getElementById('resumen').textContent = activos + (activos === 1 ? ' activa' : ' activas')
        + ' · ' + inactivas + (inactivas === 1 ? ' inactiva' : ' inactivas');
    document.getElementById('cantidad').textContent = filtrados.length + ' resultados';
    document.getElementById('vacio').hidden = filtrados.length > 0;
    document.getElementById('vacio').textContent = tradiciones.length === 0
        ? 'Aún no hay tradiciones. Registra la primera con el formulario.'
        : 'No hay tradiciones que coincidan con esta búsqueda.';
    for (const tradicion of filtrados) {
        const fila = document.createElement('tr');
        const nombre = agregarCelda(fila, tradicion.nombre);
        const tipo = document.createElement('small');
        tipo.className = 'd-block text-secondary mt-1';
        tipo.textContent = tradicion.tipo_nombre;
        nombre.appendChild(tipo);
        agregarCelda(fila, tradicion.municipio);
        const estado = document.createElement('span');
        estado.className = 'estado' + (tradicion.activo ? '' : ' inactivo');
        estado.textContent = tradicion.activo ? 'Activa' : 'Inactiva';
        agregarCelda(fila, '').appendChild(estado);
        const acciones = agregarCelda(fila, '');
        const botones = document.createElement('div');
        botones.className = 'acciones';
        acciones.appendChild(botones);
        agregarBoton(botones, 'Ver', 'btn-outline-secondary', () => verTradicion(tradicion.id));
        if (tradicion.activo) {
            agregarBoton(botones, 'Editar', 'btn-outline-primary', () => editarTradicion(tradicion.id));
            agregarBoton(botones, 'Desactivar', 'btn-outline-danger', () => desactivarTradicion(tradicion.id));
        }
        lista.appendChild(fila);
    }
}

async function verTradicion(id) {
    try {
        ocultarMensaje();
        const tradicion = await peticion('/api/tradiciones/' + id + '/');
        document.getElementById('detalle-titulo').textContent = tradicion.nombre;
        document.getElementById('detalle-ubicacion').textContent = tradicion.municipio + ' · ' + tradicion.tipo_nombre;
        document.getElementById('detalle-lugar').textContent = 'Lugar: ' + (tradicion.lugar_nombre || 'Sin lugar asociado');
        document.getElementById('detalle-epoca').textContent = 'Época: ' + (tradicion.epoca || 'Sin especificar');
        document.getElementById('detalle-descripcion').textContent = tradicion.descripcion;
        document.getElementById('detalle').hidden = false;
        document.getElementById('detalle').scrollIntoView({ block: 'nearest' });
    } catch (error) { mostrarMensaje(error.message); }
}

// formulario
function limpiarFormulario() {
    editando = null;
    formulario.reset();
    llenarLugares();
    document.getElementById('titulo-form').textContent = 'Agregar una tradición';
    document.getElementById('guardar').textContent = 'Guardar tradición';
    document.getElementById('cancelar').hidden = true;
}

async function editarTradicion(id) {
    try {
        ocultarMensaje();
        const tradicion = await peticion('/api/tradiciones/' + id + '/');
        if (!tradicion.activo) throw new Error('La tradición está inactiva y no se puede editar.');
        editando = id;
        for (const campo of ['nombre', 'municipio', 'tipo', 'epoca', 'descripcion']) {
            document.getElementById(campo).value = tradicion[campo];
        }
        llenarLugares(tradicion.lugar === null ? '' : String(tradicion.lugar));
        document.getElementById('titulo-form').textContent = 'Editar tradición';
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
    const datos = {};
    for (const campo of ['nombre', 'municipio', 'tipo', 'epoca', 'descripcion']) {
        datos[campo] = document.getElementById(campo).value.trim();
    }
    const seleccionado = document.getElementById('lugar').value;
    datos.lugar = seleccionado ? Number(seleccionado) : null;
    const actualizando = editando !== null;
    try {
        const ruta = actualizando ? '/api/tradiciones/' + editando + '/' : '/api/tradiciones/';
        await peticion(ruta, actualizando ? 'PUT' : 'POST', datos);
        limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await recargar();
        mostrarMensaje(actualizando ? 'Los cambios fueron guardados.' : 'La tradición fue registrada.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

// ** Eliminar: DELETE a la API; es borrado logico, el registro se conserva
async function desactivarTradicion(id) {
    const tradicion = tradiciones.find(item => item.id === id);
    if (!confirm('¿Desactivar "' + tradicion.nombre + '"? Su información se conservará.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/tradiciones/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await recargar();
        mostrarMensaje('Tradición desactivada. Puedes verla marcando "Mostrar también inactivas".', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('lugar').addEventListener('change', () => {
    const sitio = sitios.find(item => String(item.id) === document.getElementById('lugar').value);
    if (sitio) document.getElementById('municipio').value = sitio.municipio;
});
document.getElementById('buscar').addEventListener('input', mostrarTradiciones);
document.getElementById('ver-inactivas').addEventListener('change', mostrarTradiciones);
document.getElementById('cancelar').addEventListener('click', limpiarFormulario);
document.getElementById('cerrar-detalle').addEventListener('click', () => document.getElementById('detalle').hidden = true);

// inicio
iniciar();
