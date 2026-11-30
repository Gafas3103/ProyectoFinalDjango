// datos
let lugares = [];
let editando = null;
const sesion = 'rutas_historia_sesion';
const formulario = document.getElementById('form-lugar');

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
    lugares = [];
    limpiarFormulario();
    document.getElementById('form-login').reset();
    document.getElementById('buscar').value = '';
    document.getElementById('ver-inactivos').checked = false;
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
        await cargarLugares();
    } catch (error) {
        mostrarMensaje(error.message === 'Failed to fetch' ? 'No hay conexión con el servidor.' : error.message);
    } finally {
        boton.disabled = false;
        boton.textContent = 'Ingresar';
    }
});

// consultas
async function cargarLugares() {
    const boton = document.getElementById('recargar');
    boton.disabled = true;
    try {
        lugares = await peticion('/api/lugares/?incluir_inactivos=1');
        mostrarLugares();
    } finally {
        boton.disabled = false;
    }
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
        await cargarLugares();
        mostrarMensaje(actualizando ? 'Los cambios fueron guardados.' : 'El lugar fue registrado.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

async function desactivarLugar(id) {
    const lugar = lugares.find(item => item.id === id);
    if (!confirm('¿Desactivar "' + lugar.nombre + '"? Su información se conservará.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/lugares/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await cargarLugares();
        mostrarMensaje('Lugar desactivado. Puedes verlo marcando "Mostrar también inactivos".', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('salir').addEventListener('click', cerrarSesion);
document.getElementById('buscar').addEventListener('input', mostrarLugares);
document.getElementById('ver-inactivos').addEventListener('change', mostrarLugares);
document.getElementById('cancelar').addEventListener('click', limpiarFormulario);
document.getElementById('cerrar-detalle').addEventListener('click', () => document.getElementById('detalle').hidden = true);
document.getElementById('recargar').addEventListener('click', async () => {
    try { ocultarMensaje(); await cargarLugares(); }
    catch (error) { mostrarMensaje(error.message); }
});

// inicio
mostrarPantalla(Boolean(obtenerSesion()));
if (obtenerSesion()) cargarLugares().catch(error => mostrarMensaje(error.message));
