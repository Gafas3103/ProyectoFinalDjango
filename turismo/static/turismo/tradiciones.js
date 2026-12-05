// datos
let tradiciones = [];
let sitios = [];
let editando = null;
const sesion = 'rutas_historia_sesion';
const formulario = document.getElementById('form-tradicion');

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
    tradiciones = [];
    sitios = [];
    limpiarFormulario();
    document.getElementById('form-login').reset();
    document.getElementById('buscar').value = '';
    document.getElementById('ver-inactivas').checked = false;
    document.getElementById('detalle').hidden = true;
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
        await cargarTradiciones();
    } catch (error) {
        mostrarMensaje(error.message === 'Failed to fetch' ? 'No hay conexión con el servidor.' : error.message);
    } finally {
        boton.disabled = false;
        boton.textContent = 'Ingresar';
    }
});

// consultas
async function cargarTradiciones() {
    const boton = document.getElementById('recargar');
    boton.disabled = true;
    try {
        const seleccionado = document.getElementById('lugar').value;
        [tradiciones, sitios] = await Promise.all([
            peticion('/api/tradiciones/?incluir_inactivas=1'),
            peticion('/api/lugares/?incluir_inactivos=1')
        ]);
        llenarLugares(seleccionado);
        mostrarTradiciones();
    } finally {
        boton.disabled = false;
    }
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

function textoBusqueda(texto) {
    return texto.toLocaleLowerCase('es').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
}

function agregarCelda(fila, texto) {
    const celda = document.createElement('td');
    celda.textContent = texto;
    fila.appendChild(celda);
    return celda;
}

function agregarBoton(celda, texto, clase, accion) {
    const boton = document.createElement('button');
    boton.type = 'button';
    boton.textContent = texto;
    boton.className = 'btn btn-sm ' + clase;
    boton.addEventListener('click', accion);
    celda.appendChild(boton);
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
        await cargarTradiciones();
        mostrarMensaje(actualizando ? 'Los cambios fueron guardados.' : 'La tradición fue registrada.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

async function desactivarTradicion(id) {
    const tradicion = tradiciones.find(item => item.id === id);
    if (!confirm('¿Desactivar "' + tradicion.nombre + '"? Su información se conservará.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/tradiciones/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await cargarTradiciones();
        mostrarMensaje('Tradición desactivada. Puedes verla marcando "Mostrar también inactivas".', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('lugar').addEventListener('change', () => {
    const sitio = sitios.find(item => String(item.id) === document.getElementById('lugar').value);
    if (sitio) document.getElementById('municipio').value = sitio.municipio;
});
document.getElementById('salir').addEventListener('click', cerrarSesion);
document.getElementById('buscar').addEventListener('input', mostrarTradiciones);
document.getElementById('ver-inactivas').addEventListener('change', mostrarTradiciones);
document.getElementById('cancelar').addEventListener('click', limpiarFormulario);
document.getElementById('cerrar-detalle').addEventListener('click', () => document.getElementById('detalle').hidden = true);
document.getElementById('recargar').addEventListener('click', async () => {
    try { ocultarMensaje(); await cargarTradiciones(); }
    catch (error) { mostrarMensaje(error.message); }
});

// inicio
mostrarPantalla(Boolean(obtenerSesion()));
if (obtenerSesion()) cargarTradiciones().catch(error => mostrarMensaje(error.message));
