// datos
let eventos = [];
let sitios = [];
let editando = null;
let tradiciones = [];
const sesion = 'rutas_historia_sesion';
const formulario = document.getElementById('form-evento');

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
    tradiciones = [];
    sitios = [];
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
        await cargarEventos();
    } catch (error) {
        mostrarMensaje(error.message === 'Failed to fetch' ? 'No hay conexión con el servidor.' : error.message);
    } finally {
        boton.disabled = false;
        boton.textContent = 'Ingresar';
    }
});

// consultas
async function cargarEventos() {
    const boton = document.getElementById('recargar');
    boton.disabled = true;
    try {
        [eventos, sitios, tradiciones] = await Promise.all([
            peticion('/api/eventos/?incluir_inactivos=1'),
            peticion('/api/lugares/?incluir_inactivos=1'),
            peticion('/api/tradiciones/?incluir_inactivas=1')
        ]);
        llenarLugares(document.getElementById('lugar').value);
        llenarTradiciones(document.getElementById('tradicion').value);
        mostrarEventos();
    } finally {
        boton.disabled = false;
    }
}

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

function formatoPrecio(texto) {
    const valor = Number(texto);
    return valor === 0 ? 'Entrada libre' : valor.toLocaleString('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 });
}

function estadoEvento(evento) {
    if (!evento.activo) return ['Inactivo', ' inactivo'];
    return evento.realizado ? ['Realizado', ' realizado'] : ['Programado', ''];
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
        await cargarEventos();
        mostrarMensaje(actualizando ? 'Los cambios fueron guardados.' : 'El evento fue programado.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

async function desactivarEvento(id) {
    const evento = eventos.find(item => item.id === id);
    if (!confirm('¿Desactivar "' + evento.nombre + '"? Su información se conservará.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/eventos/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await cargarEventos();
        mostrarMensaje('Evento desactivado. Puedes verlo marcando "Mostrar también inactivos".', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('lugar').addEventListener('change', () => llenarTradiciones());
document.getElementById('salir').addEventListener('click', cerrarSesion);
document.getElementById('buscar').addEventListener('input', mostrarEventos);
document.getElementById('ver-inactivos').addEventListener('change', mostrarEventos);
document.getElementById('cancelar').addEventListener('click', limpiarFormulario);
document.getElementById('cerrar-detalle').addEventListener('click', () => document.getElementById('detalle').hidden = true);
document.getElementById('recargar').addEventListener('click', async () => {
    try { ocultarMensaje(); await cargarEventos(); }
    catch (error) { mostrarMensaje(error.message); }
});

// inicio
mostrarPantalla(Boolean(obtenerSesion()));
if (obtenerSesion()) cargarEventos().catch(error => mostrarMensaje(error.message));
