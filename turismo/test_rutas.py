from types import SimpleNamespace
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase
from rest_framework.test import APITestCase
from turismo.models import LugarCultural, RutaCultural, ParadaRuta, Tradicion
from turismo.service.rutas_service import RutasService


# repositorio falso: permite probar las reglas sin base de datos
class RepositorioFalso:
    def __init__(self, repetida=False, actuales=None):
        self.repetida = repetida
        self.actuales = actuales or []
        self.guardado = None

    def buscar_repetida(self, nombre, municipio, excluir_id=None):
        return self.repetida

    def lugares_de(self, ruta):
        return self.actuales

    def crear(self, **data):
        self.guardado = data
        return data

    def actualizar(self, ruta, **data):
        self.guardado = data
        return ruta


def lugar_falso(id, municipio='San José', activo=True):
    return SimpleNamespace(pk=id, nombre=f'Lugar {id}', municipio=municipio, activo=activo)


# pruebas unitarias aisladas del servicio
class RutasServiceUnitTests(SimpleTestCase):
    def servicio(self, **opciones):
        self.repositorio = RepositorioFalso(**opciones)
        return RutasService(self.repositorio)

    def datos(self, **cambios):
        return dict({'nombre': 'Ruta', 'municipio': 'San José', 'lugares': [lugar_falso(1), lugar_falso(2)]}, **cambios)

    def test_crea_con_lugares_validos(self):
        self.servicio().crear(**self.datos())
        self.assertEqual(len(self.repositorio.guardado['lugares']), 2)

    def test_rechaza_ruta_repetida(self):
        with self.assertRaisesMessage(ValueError, 'Ya existe esa ruta'):
            self.servicio(repetida=True).crear(**self.datos())

    def test_rechaza_ruta_sin_lugares(self):
        with self.assertRaisesMessage(ValueError, 'al menos un lugar'):
            self.servicio().crear(**self.datos(lugares=[]))

    def test_rechaza_lugar_repetido_en_la_ruta(self):
        with self.assertRaisesMessage(ValueError, 'no puede repetirse'):
            self.servicio().crear(**self.datos(lugares=[lugar_falso(1), lugar_falso(1)]))

    def test_rechaza_lugar_inactivo_nuevo(self):
        with self.assertRaisesMessage(ValueError, 'lugares activos'):
            self.servicio().crear(**self.datos(lugares=[lugar_falso(1, activo=False)]))

    def test_rechaza_lugar_de_otro_municipio(self):
        with self.assertRaisesMessage(ValueError, 'municipio de la ruta'):
            self.servicio().crear(**self.datos(lugares=[lugar_falso(1, municipio='Otro lugar')]))

    def test_municipio_se_compara_sin_mayusculas_ni_espacios(self):
        self.servicio().crear(**self.datos(municipio='  san   josé ', lugares=[lugar_falso(1, municipio='SAN JOSÉ')]))
        self.assertIsNotNone(self.repositorio.guardado)

    def test_no_edita_una_ruta_inactiva(self):
        ruta = SimpleNamespace(pk=1, nombre='Ruta', municipio='San José', activo=False)
        with self.assertRaisesMessage(ValueError, 'inactiva'):
            self.servicio().actualizar(ruta, nombre='Nueva')

    def test_conserva_lugar_inactivo_que_ya_estaba(self):
        inactivo = lugar_falso(1, activo=False)
        ruta = SimpleNamespace(pk=1, nombre='Ruta', municipio='San José', activo=True)
        servicio = self.servicio(actuales=[inactivo])
        servicio.actualizar(ruta, nombre='Ruta nueva')
        servicio.actualizar(ruta, lugares=[inactivo, lugar_falso(2)])
        self.assertEqual(len(self.repositorio.guardado['lugares']), 2)

    def test_cambiar_municipio_revisa_los_lugares_actuales(self):
        ruta = SimpleNamespace(pk=1, nombre='Ruta', municipio='San José', activo=True)
        with self.assertRaisesMessage(ValueError, 'municipio de la ruta'):
            self.servicio(actuales=[lugar_falso(1)]).actualizar(ruta, municipio='Otro lugar')


# pruebas de la API
class RutasApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user('rutas', password='PruebaRutas2026!')

    def setUp(self):
        self.client.force_authenticate(self.usuario)
        texto = 'Lugar de ejemplo para comprobar las rutas culturales.'
        self.lugar1 = LugarCultural.objects.create(nombre='Casa de la Cultura', municipio='San José', descripcion=texto)
        self.lugar2 = LugarCultural.objects.create(nombre='Museo Comunitario', municipio='San José', descripcion=texto)
        self.lugar3 = LugarCultural.objects.create(nombre='Parque de la Memoria', municipio='San José', descripcion=texto)
        self.datos = {
            'nombre': 'Recorrido de la memoria', 'municipio': 'San José', 'duracion_minutos': 90,
            'descripcion': 'Ruta de ejemplo para recorrer los lugares culturales de la comunidad.',
            'lugares': [self.lugar2.pk, self.lugar1.pk]
        }
        self.ruta = RutaCultural.objects.create(**{k: v for k, v in self.datos.items() if k != 'lugares'})
        ParadaRuta.objects.create(ruta=self.ruta, lugar=self.lugar1, orden=1)
        ParadaRuta.objects.create(ruta=self.ruta, lugar=self.lugar2, orden=2)
        self.url = f'/api/rutas/{self.ruta.pk}/'

    def test_pide_jwt(self):
        self.client.force_authenticate(None)
        for metodo, url in [('get', '/api/rutas/'), ('post', '/api/rutas/'), ('get', self.url),
                            ('put', self.url), ('patch', self.url), ('delete', self.url)]:
            self.assertEqual(getattr(self.client, metodo)(url).status_code, 401)

    def test_crear_guarda_el_orden_de_las_paradas(self):
        response = self.client.post('/api/rutas/', dict(self.datos, nombre='Otra ruta'), format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['lugares'], [self.lugar2.pk, self.lugar1.pk])
        self.assertEqual([p['orden'] for p in response.data['paradas']], [1, 2])
        self.assertEqual(response.data['paradas'][0]['lugar_nombre'], 'Museo Comunitario')

    def test_listar_y_consultar(self):
        self.assertEqual(len(self.client.get('/api/rutas/').data), 1)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['lugares'], [self.lugar1.pk, self.lugar2.pk])

    def test_consultar_inexistente(self):
        self.assertEqual(self.client.get('/api/rutas/9999/').status_code, 404)

    def test_rechaza_datos_invalidos(self):
        for cambios in [{'duracion_minutos': 0}, {'duracion_minutos': 1441}, {'nombre': '@@'},
                        {'municipio': 'San123'}, {'descripcion': 'corta'}, {'lugares': []}, {'lugares': [9999]}]:
            response = self.client.post('/api/rutas/', dict(self.datos, **dict({'nombre': 'Ruta nueva'}, **cambios)), format='json')
            self.assertEqual(response.status_code, 400, cambios)

    def test_rechaza_reglas_del_servicio(self):
        otro = LugarCultural.objects.create(nombre='Plaza', municipio='Otro lugar', descripcion='Lugar de otro municipio para probar.')
        casos = [
            dict(self.datos, nombre='RECORRIDO DE LA MEMORIA'),
            dict(self.datos, nombre='Ruta nueva', lugares=[self.lugar1.pk, self.lugar1.pk]),
            dict(self.datos, nombre='Ruta nueva', lugares=[otro.pk]),
        ]
        for caso in casos:
            self.assertEqual(self.client.post('/api/rutas/', caso, format='json').status_code, 400)

    def test_rechaza_lugar_inactivo_nuevo(self):
        self.lugar3.activo = False
        self.lugar3.save()
        response = self.client.post('/api/rutas/', dict(self.datos, nombre='Ruta nueva', lugares=[self.lugar3.pk]), format='json')
        self.assertEqual(response.status_code, 400)

    def test_actualizar_reordena_y_cambia_paradas(self):
        response = self.client.put(self.url, dict(self.datos, lugares=[self.lugar3.pk, self.lugar2.pk, self.lugar1.pk]), format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['lugares'], [self.lugar3.pk, self.lugar2.pk, self.lugar1.pk])
        self.assertEqual(ParadaRuta.objects.filter(ruta=self.ruta).count(), 3)

    def test_patch_sin_lugares_conserva_las_paradas(self):
        response = self.client.patch(self.url, {'duracion_minutos': 45}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['duracion_minutos'], 45)
        self.assertEqual(response.data['lugares'], [self.lugar1.pk, self.lugar2.pk])

    def test_desactivar_conserva_el_registro_y_las_paradas(self):
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.ruta.refresh_from_db()
        self.assertFalse(self.ruta.activo)
        self.assertEqual(ParadaRuta.objects.filter(ruta=self.ruta).count(), 2)
        self.assertEqual(len(self.client.get('/api/rutas/').data), 0)
        self.assertEqual(len(self.client.get('/api/rutas/?incluir_inactivas=1').data), 1)
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_no_edita_ruta_inactiva(self):
        self.client.delete(self.url)
        self.assertEqual(self.client.put(self.url, self.datos, format='json').status_code, 400)
        self.assertEqual(self.client.patch(self.url, {'duracion_minutos': 5}, format='json').status_code, 400)

    def test_lugar_desactivado_se_conserva_en_la_ruta(self):
        self.client.delete(f'/api/lugares/{self.lugar1.pk}/')
        response = self.client.get(self.url)
        self.assertEqual(response.data['lugares'], [self.lugar1.pk, self.lugar2.pk])
        self.assertFalse(response.data['paradas'][0]['lugar_activo'])
        # la ruta se puede seguir editando sin quitar el lugar
        self.assertEqual(self.client.put(self.url, dict(self.datos, lugares=[self.lugar1.pk, self.lugar2.pk]), format='json').status_code, 200)

    def test_lugar_con_rutas_no_cambia_de_municipio(self):
        response = self.client.patch(f'/api/lugares/{self.lugar1.pk}/', {'municipio': 'Otro lugar'}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('rutas', response.data['detail'])
        self.assertEqual(self.client.patch(f'/api/lugares/{self.lugar1.pk}/', {'municipio': 'SAN JOSÉ'}, format='json').status_code, 200)

    def test_pantalla_y_menu(self):
        self.assertContains(self.client.get('/rutas/'), 'Rutas culturales')
        self.assertContains(self.client.get('/'), 'href="/rutas/"')
