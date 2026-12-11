import http from 'k6/http';
import { check, fail, sleep } from 'k6';

// configuracion
const url = (__ENV.K6_URL || 'http://127.0.0.1:8002').replace(/\/$/, '');
const perfil = __ENV.K6_PERFIL || 'carga';
const recursos = ['lugares', 'tradiciones', 'rutas', 'eventos', 'reservas', 'resenas'];
if (!['humo', 'carga'].includes(perfil)) throw new Error('Usa el perfil humo o carga.');

const limites = {
    http_req_failed: ['rate<0.01'],
    checks: ['rate==1'],
};
for (const recurso of recursos) {
    limites[`http_req_duration{name:${recurso}}`] = ['p(95)<1000'];
}

export const options = {
    ...(perfil === 'humo'
        ? { vus: 1, duration: '10s' }
        : { stages: [
            { duration: '10s', target: 5 },
            { duration: '20s', target: 10 },
            { duration: '20s', target: 10 },
            { duration: '10s', target: 0 },
        ] }),
    thresholds: limites,
    gracefulStop: '5s',
    summaryTrendStats: ['avg', 'min', 'med', 'max', 'p(90)', 'p(95)'],
};

// login: el token se comparte para medir las consultas
export function setup() {
    if (!__ENV.CYPRESS_USUARIO || !__ENV.CYPRESS_CLAVE) {
        fail('Faltan CYPRESS_USUARIO y CYPRESS_CLAVE del usuario de pruebas.');
    }
    const respuesta = http.post(`${url}/api/token/`, JSON.stringify({
        username: __ENV.CYPRESS_USUARIO,
        password: __ENV.CYPRESS_CLAVE,
    }), {
        headers: { 'Content-Type': 'application/json' },
        tags: { name: 'login' },
        timeout: '10s',
    });
    let token;
    try { token = respuesta.json('access'); } catch (_) { /* se valida abajo */ }
    const correcto = check(respuesta, {
        'login devuelve 200': r => r.status === 200,
        'login entrega JWT': () => typeof token === 'string' && token.length > 0,
    });
    if (!correcto) fail('No se pudo iniciar sesion. Revisa el servidor y el usuario e2e.');
    return { token };
}

// cada usuario consulta los seis modulos y espera un segundo
export default function (datos) {
    for (const recurso of recursos) {
        const respuesta = http.get(`${url}/api/${recurso}/`, {
            headers: { Authorization: `Bearer ${datos.token}` },
            tags: { name: recurso },
            timeout: '10s',
        });
        check(respuesta, {
            [`${recurso}: HTTP 200`]: r => r.status === 200,
            [`${recurso}: lista JSON`]: r => {
                try { return Array.isArray(r.json()); } catch (_) { return false; }
            },
        });
    }
    sleep(1);
}

// resultados sin claves ni tokens
export function handleSummary(datos) {
    const archivo = `k6/resultados/${perfil}.json`;
    // setup_data contiene el JWT: solo se guardan las metricas y comprobaciones
    const resumen = {
        metrics: datos.metrics,
        state: datos.state,
        root_group: datos.root_group,
    };
    const metricas = datos.metrics;
    const filas = recursos.map(recurso => {
        const medida = metricas[`http_req_duration{name:${recurso}}`];
        return `${recurso}: p95 ${medida ? medida.values['p(95)'].toFixed(2) : 'sin datos'} ms`;
    });
    const peticiones = metricas.http_reqs ? metricas.http_reqs.values.count : 0;
    const errores = metricas.http_req_failed ? metricas.http_req_failed.values.rate * 100 : 0;
    return {
        [archivo]: JSON.stringify({
            fecha: new Date().toISOString(),
            perfil,
            url,
            resumen,
        }, null, 2),
        stdout: `\nPeticiones: ${peticiones}. Errores HTTP: ${errores.toFixed(2)} %.\n${filas.join('\n')}\nResultados: ${archivo}\n`,
    };
}
