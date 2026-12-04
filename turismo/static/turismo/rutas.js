// datos
let rutas = [];
let sitios = [];
let editando = null;
let paradas = [];
const sesion = 'rutas_historia_sesion';
const formulario = document.getElementById('form-ruta');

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
    rutas = [];
    paradas = [];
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
        await cargarRutas();
    } catch (error) {
        mostrarMensaje(error.message === 'Failed to fetch' ? 'No hay conexión con el servidor.' : error.message);
    } finally {
        boton.disabled = false;
        boton.textContent = 'Ingresar';
    }
});

// consultas
async function cargarRutas() {
    const boton = document.getElementById('recargar');
    boton.disabled = true;
    try {
        [rutas, sitios] = await Promise.all([
            peticion('/api/rutas/?incluir_inactivas=1'),
            peticion('/api/lugares/?incluir_inactivos=1')
        ]);
        llenarLugares();
        mostrarRutas();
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

function agregarCelda(fila, texto) {
    const celda = document.createElement('td');
    celda.textContent = texto;
    fila.appendChild(celda);
    return celda;
}

function agregarBoton(contenedor, texto, clase, accion, etiqueta = '') {
    const boton = document.createElement('button');
    boton.type = 'button';
    boton.textContent = texto;
    boton.className = 'btn btn-sm ' + clase;
    if (etiqueta) boton.setAttribute('aria-label', etiqueta);
    boton.addEventListener('click', accion);
    contenedor.appendChild(boton);
}

function mostrarRutas() {
    const lista = document.getElementById('lista');
    lista.replaceChildren();
    const buscar = textoBusqueda(document.getElementById('buscar').value.trim());
    const incluir = document.getElementById('ver-inactivas').checked;
    const filtradas = rutas.filter(ruta => {
        return (incluir || ruta.activo) && textoBusqueda(ruta.nombre + ' ' + ruta.municipio).includes(buscar);
    });
    const activas = rutas.filter(ruta => ruta.activo).length;
    const inactivas = rutas.length - activas;
    document.getElementById('resumen').textContent = activas + (activas === 1 ? ' activa' : ' activas')
        + ' · ' + inactivas + (inactivas === 1 ? ' inactiva' : ' inactivas');
    document.getElementById('cantidad').textContent = filtradas.length + ' resultados';
    document.getElementById('vacio').hidden = filtradas.length > 0;
    document.getElementById('vacio').textContent = rutas.length === 0
        ? 'Aún no hay rutas. Registra la primera con el formulario.'
        : 'No hay rutas que coincidan con esta búsqueda.';
    for (const ruta of filtradas) {
        const fila = document.createElement('tr');
        const nombre = agregarCelda(fila, ruta.nombre);
        const resumen = document.createElement('small');
        resumen.className = 'd-block text-secondary mt-1';
        resumen.textContent = ruta.paradas.length + (ruta.paradas.length === 1 ? ' parada' : ' paradas') + ' · ' + ruta.duracion_minutos + ' min';
        nombre.appendChild(resumen);
        agregarCelda(fila, ruta.municipio);
        const estado = document.createElement('span');
        estado.className = 'estado' + (ruta.activo ? '' : ' inactivo');
        estado.textContent = ruta.activo ? 'Activa' : 'Inactiva';
        agregarCelda(fila, '').appendChild(estado);
        const acciones = agregarCelda(fila, '');
        const botones = document.createElement('div');
        botones.className = 'acciones';
        acciones.appendChild(botones);
        agregarBoton(botones, 'Ver', 'btn-outline-secondary', () => verRuta(ruta.id));
        if (ruta.activo) {
            agregarBoton(botones, 'Editar', 'btn-outline-primary', () => editarRuta(ruta.id));
            agregarBoton(botones, 'Desactivar', 'btn-outline-danger', () => desactivarRuta(ruta.id));
        }
        lista.appendChild(fila);
    }
}

async function verRuta(id) {
    try {
        ocultarMensaje();
        const ruta = await peticion('/api/rutas/' + id + '/');
        document.getElementById('detalle-titulo').textContent = ruta.nombre;
        document.getElementById('detalle-ubicacion').textContent = ruta.municipio + ' · ' + ruta.duracion_minutos + ' minutos';
        document.getElementById('detalle-descripcion').textContent = ruta.descripcion;
        const lista = document.getElementById('detalle-paradas');
        lista.replaceChildren();
        for (const parada of ruta.paradas) {
            const item = document.createElement('li');
            item.textContent = parada.lugar_nombre + (parada.lugar_activo ? '' : ' (lugar inactivo)');
            lista.appendChild(item);
        }
        document.getElementById('detalle').hidden = false;
        document.getElementById('detalle').scrollIntoView({ block: 'nearest' });
    } catch (error) { mostrarMensaje(error.message); }
}

// paradas del formulario
function llenarLugares() {
    const selector = document.getElementById('lugar');
    const municipio = document.getElementById('municipio').value;
    selector.replaceChildren();
    const ninguno = document.createElement('option');
    ninguno.value = '';
    ninguno.textContent = 'Selecciona un lugar';
    selector.appendChild(ninguno);
    for (const sitio of sitios) {
        if (!sitio.activo || paradas.some(parada => parada.lugar === sitio.id)) continue;
        if (municipio.trim() && !mismoTexto(sitio.municipio, municipio)) continue;
        const opcion = document.createElement('option');
        opcion.value = sitio.id;
        opcion.textContent = sitio.nombre + ' · ' + sitio.municipio;
        selector.appendChild(opcion);
    }
}

function mostrarParadas() {
    const lista = document.getElementById('paradas');
    lista.replaceChildren();
    document.getElementById('sin-paradas').hidden = paradas.length > 0;
    paradas.forEach((parada, posicion) => {
        const item = document.createElement('li');
        const texto = document.createElement('span');
        texto.textContent = parada.lugar_nombre + (parada.lugar_activo ? '' : ' (inactivo)');
        item.appendChild(texto);
        const botones = document.createElement('span');
        botones.className = 'acciones';
        item.appendChild(botones);
        if (posicion > 0) agregarBoton(botones, '↑', 'btn-outline-secondary', () => moverParada(posicion, -1), 'Subir ' + parada.lugar_nombre);
        if (posicion < paradas.length - 1) agregarBoton(botones, '↓', 'btn-outline-secondary', () => moverParada(posicion, 1), 'Bajar ' + parada.lugar_nombre);
        agregarBoton(botones, 'Quitar', 'btn-outline-danger', () => quitarParada(posicion));
        lista.appendChild(item);
    });
    llenarLugares();
}

function agregarParada() {
    const seleccionado = Number(document.getElementById('lugar').value);
    const sitio = sitios.find(item => item.id === seleccionado);
    if (!sitio) return mostrarMensaje('Selecciona un lugar para agregarlo como parada.');
    ocultarMensaje();
    paradas.push({ lugar: sitio.id, lugar_nombre: sitio.nombre, lugar_activo: sitio.activo });
    mostrarParadas();
}

function moverParada(posicion, cambio) {
    const [parada] = paradas.splice(posicion, 1);
    paradas.splice(posicion + cambio, 0, parada);
    mostrarParadas();
}

function quitarParada(posicion) {
    paradas.splice(posicion, 1);
    mostrarParadas();
}

// formulario
function limpiarFormulario() {
    editando = null;
    paradas = [];
    formulario.reset();
    mostrarParadas();
    document.getElementById('titulo-form').textContent = 'Agregar una ruta';
    document.getElementById('guardar').textContent = 'Guardar ruta';
    document.getElementById('cancelar').hidden = true;
}

async function editarRuta(id) {
    try {
        ocultarMensaje();
        const ruta = await peticion('/api/rutas/' + id + '/');
        if (!ruta.activo) throw new Error('La ruta está inactiva y no se puede editar.');
        editando = id;
        document.getElementById('nombre').value = ruta.nombre;
        document.getElementById('municipio').value = ruta.municipio;
        document.getElementById('duracion').value = ruta.duracion_minutos;
        document.getElementById('descripcion').value = ruta.descripcion;
        paradas = ruta.paradas.map(parada => ({ lugar: parada.lugar, lugar_nombre: parada.lugar_nombre, lugar_activo: parada.lugar_activo }));
        mostrarParadas();
        document.getElementById('titulo-form').textContent = 'Editar ruta';
        document.getElementById('guardar').textContent = 'Guardar cambios';
        document.getElementById('cancelar').hidden = false;
        document.getElementById('nombre').focus();
    } catch (error) { mostrarMensaje(error.message); }
}

formulario.addEventListener('submit', async (evento) => {
    evento.preventDefault();
    ocultarMensaje();
    if (paradas.length === 0) return mostrarMensaje('Agrega al menos una parada a la ruta.');
    const boton = document.getElementById('guardar');
    boton.disabled = true;
    const datos = {
        nombre: document.getElementById('nombre').value.trim(),
        municipio: document.getElementById('municipio').value.trim(),
        descripcion: document.getElementById('descripcion').value.trim(),
        duracion_minutos: Number(document.getElementById('duracion').value),
        lugares: paradas.map(parada => parada.lugar)
    };
    const actualizando = editando !== null;
    try {
        const ruta = actualizando ? '/api/rutas/' + editando + '/' : '/api/rutas/';
        await peticion(ruta, actualizando ? 'PUT' : 'POST', datos);
        limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await cargarRutas();
        mostrarMensaje(actualizando ? 'Los cambios fueron guardados.' : 'La ruta fue registrada.', 'success');
    } catch (error) { mostrarMensaje(error.message); }
    finally { boton.disabled = false; }
});

async function desactivarRuta(id) {
    const ruta = rutas.find(item => item.id === id);
    if (!confirm('¿Desactivar "' + ruta.nombre + '"? Su información se conservará.')) return;
    try {
        ocultarMensaje();
        await peticion('/api/rutas/' + id + '/', 'DELETE');
        if (editando === id) limpiarFormulario();
        document.getElementById('detalle').hidden = true;
        await cargarRutas();
        mostrarMensaje('Ruta desactivada. Puedes verla marcando "Mostrar también inactivas".', 'success');
    } catch (error) { mostrarMensaje(error.message); }
}

// botones
document.getElementById('municipio').addEventListener('input', llenarLugares);
document.getElementById('agregar-parada').addEventListener('click', agregarParada);
document.getElementById('salir').addEventListener('click', cerrarSesion);
document.getElementById('buscar').addEventListener('input', mostrarRutas);
document.getElementById('ver-inactivas').addEventListener('change', mostrarRutas);
document.getElementById('cancelar').addEventListener('click', limpiarFormulario);
document.getElementById('cerrar-detalle').addEventListener('click', () => document.getElementById('detalle').hidden = true);
document.getElementById('recargar').addEventListener('click', async () => {
    try { ocultarMensaje(); await cargarRutas(); }
    catch (error) { mostrarMensaje(error.message); }
});

// inicio
mostrarPantalla(Boolean(obtenerSesion()));
if (obtenerSesion()) cargarRutas().catch(error => mostrarMensaje(error.message));
