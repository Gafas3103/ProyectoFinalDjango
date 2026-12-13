// Pantalla de lugares: usa las funciones de comun.js (sesion, login y peticion)
// datos
let lugares = [];
let editando = null;
const formulario = document.getElementById('form-lugar');

// al cerrar sesion se borra lo que se veia
function limpiarPantalla() {
    lugares = [];
    limpiarFormulario();
    document.getElementById('buscar').value = '';
    document.getElementById('ver-inactivos').checked = false;
    document.getElementById('detalle').hidden = true;
    document.getElementById('lista').replaceChildren();
}

// consultas
// ** Por peticion a la API traemos los datos que muestra esta pantalla
async function cargarDatos() {
    lugares = await peticion('/api/lugares/?incluir_inactivos=1');
    mostrarLugares();
}

function mostrarLugares() {
    const lista = document.getElementById('lista');
    lista.replaceChildren();
    const buscar = textoBusqueda(document.getElementById('buscar').value.trim());
    const incluir = document.getElementById('ver-inactivos').checked;
    const filtrados = lugares.filter(lugar => {
        return (incluir || lugar.activo) && textoBusqueda(lugar.nombre + ' ' + lugar.municipio).includes(buscar);
    });
    const activos = lugares.filter(lugar => lugar.activo).length;
    const inactivos = lugares.length - activos;
    document.getElementById('resumen').textContent = activos + (activos === 1 ? ' activo' : ' activos')
        + ' · ' + inactivos + (inactivos === 1 ? ' inactivo' : ' inactivos');
    document.getElementById('cantidad').textContent = filtrados.length + ' resultados';
    document.getElementById('vacio').hidden = filtrados.length > 0;
    document.getElementById('vacio').textContent = lugares.length === 0
        ? 'Aún no hay lugares. Registra el primero con el formulario.'
        : 'No hay lugares que coincidan con esta búsqueda.';
    for (const lugar of filtrados) {
        const fila = document.createElement('tr');
        agregarCelda(fila, lugar.nombre);
        agregarCelda(fila, lugar.municipio);
        const estado = document.createElement('span');
        estado.className = 'estado' + (lugar.activo ? '' : ' inactivo');
        estado.textContent = lugar.activo ? 'Activo' : 'Inactivo';
        agregarCelda(fila, '').appendChild(estado);
        const acciones = agregarCelda(fila, '');
        const botones = document.createElement('div');
        botones.className = 'acciones';
        acciones.appendChild(botones);
        agregarBoton(botones, 'Ver', 'btn-outline-secondary', () => verLugar(lugar.id));
        if (lugar.activo) {
            agregarBoton(botones, 'Editar', 'btn-outline-primary', () => editarLugar(lugar.id));
            agregarBoton(botones, 'Desactivar', 'btn-outline-danger', () => desactivarLugar(lugar.id));
        }
        lista.appendChild(fila);
    }
}

async function verLugar(id) {
    try {
        ocultarMensaje();
        const lugar = await peticion('/api/lugares/' + id + '/');
        document.getElementById('detalle-titulo').textContent = lugar.nombre;
        document.getElementById('detalle-ubicacion').textContent = lugar.municipio + ' · ' + (lugar.direccion || 'Sin dirección registrada');
        document.getElementById('detalle-descripcion').textContent = lugar.descripcion;
        document.getElementById('detalle').hidden = false;
        document.getElementById('detalle').scrollIntoView({ block: 'nearest' });
    } catch (error) { mostrarMensaje(error.message); }
}

// formulario
function limpiarFormulario() {
    editando = null;
    formulario.reset();
    document.getElementById('titulo-form').textContent = 'Agregar un lugar';
    document.getElementById('guardar').textContent = 'Guardar lugar';
    document.getElementById('cancelar').hidden = true;
}

async function editarLugar(id) {
    try {
        ocultarMensaje();
        const lugar = await peticion('/api/lugares/' + id + '/');
        if (!lugar.activo) throw new Error('El lugar está inactivo y no se puede editar.');
        editando = id;
        for (const campo of ['nombre', 'municipio', 'direccion', 'descripcion']) {
            document.getElementById(campo).value = lugar[campo];
        }
        document.getElementById('titulo-form').textContent = 'Editar lugar';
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
    for (const campo of ['nombre', 'municipio', 'direccion', 'descripcion']) {
        datos[campo] = document.getElementById(campo).value.trim();
    }
    const actualizando = editando !== null;
    try {
        const ruta = actualizando ? '/api/lugares/' + editando + '/' : '/api/lugares/';
        await peticion(ruta, actualizando ? 'PUT' : 'POST', datos);
        limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await recargar();
        mostrarMensaje(actualizando ? 'Los cambios fueron guardados.' : 'El lugar fue registrado.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

// ** Eliminar: DELETE a la API; es borrado logico, el registro se conserva
async function desactivarLugar(id) {
    const lugar = lugares.find(item => item.id === id);
    if (!confirm('¿Desactivar "' + lugar.nombre + '"? Su información se conservará.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/lugares/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await recargar();
        mostrarMensaje('Lugar desactivado. Puedes verlo marcando "Mostrar también inactivos".', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('buscar').addEventListener('input', mostrarLugares);
document.getElementById('ver-inactivos').addEventListener('change', mostrarLugares);
document.getElementById('cancelar').addEventListener('click', limpiarFormulario);
document.getElementById('cerrar-detalle').addEventListener('click', () => document.getElementById('detalle').hidden = true);

// inicio
iniciar();
