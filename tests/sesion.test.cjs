const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

// pantalla simulada para probar el manejo de sesion
function preparar(archivo) {
    const valores = new Map();
    const elementos = new Map();
    const contexto = vm.createContext({
        sessionStorage: {
            getItem: clave => valores.get(clave) || null,
            setItem: (clave, valor) => valores.set(clave, valor),
            removeItem: clave => valores.delete(clave)
        },
        document: {
            getElementById: id => {
                if (!elementos.has(id)) elementos.set(id, {
                    addEventListener() {}, reset() {}, replaceChildren() {}, hidden: false, value: ''
                });
                return elementos.get(id);
            }
        },
        fetch: async () => { throw new TypeError('Failed to fetch'); }
    });
    // igual que en el navegador: primero comun.js y despues el archivo de la pantalla
    for (const nombre of ['comun.js', archivo]) {
        vm.runInContext(fs.readFileSync(path.join(__dirname, '..', 'turismo', 'static', 'turismo', nombre), 'utf8'), contexto);
    }
    return { contexto, valores };
}

for (const archivo of ['lugares.js', 'tradiciones.js', 'rutas.js', 'eventos.js', 'reservas.js', 'resenas.js']) {
    test(archivo + ': una sesion corrupta vuelve al login', () => {
        const { contexto, valores } = preparar(archivo);
        valores.set('rutas_historia_sesion', '{roto');
        assert.equal(vm.runInContext('obtenerSesion()', contexto), null);
        assert.equal(valores.has('rutas_historia_sesion'), false);
    });

    test(archivo + ': rechaza una sesion sin tokens validos', () => {
        const { contexto, valores } = preparar(archivo);
        for (const dato of [{}, { access: 7, refresh: 'ejemplo' }, { access: '', refresh: 'ejemplo' }]) {
            valores.set('rutas_historia_sesion', JSON.stringify(dato));
            assert.equal(vm.runInContext('obtenerSesion()', contexto), null);
        }
    });

    test(archivo + ': explica una falla de conexion', async () => {
        const { contexto, valores } = preparar(archivo);
        valores.set('rutas_historia_sesion', JSON.stringify({ access: 'prueba', refresh: 'prueba' }));
        await assert.rejects(vm.runInContext("peticion('/api/prueba/')", contexto), /No hay conexión/);
    });

    test(archivo + ': una respuesta HTML no muestra un error de JSON', async () => {
        const { contexto, valores } = preparar(archivo);
        valores.set('rutas_historia_sesion', JSON.stringify({ access: 'prueba', refresh: 'prueba' }));
        contexto.fetch = async () => ({
            status: 500, ok: false,
            json: async () => { throw new SyntaxError('Unexpected token <'); }
        });
        await assert.rejects(vm.runInContext("peticion('/api/prueba/')", contexto), /servidor/);
    });
}
