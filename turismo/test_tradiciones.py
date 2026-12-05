from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from turismo.models import LugarCultural, Tradicion


# pruebas
class TradicionesTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user('cultura', password='PruebaCultural2026!')

    def setUp(self):
        self.client.force_authenticate(self.usuario)
        self.lugar = LugarCultural.objects.create(
            nombre='Casa de la Cultura', municipio='San José', descripcion='Espacio para compartir las tradiciones locales.'
        )
        self.datos = {
            'nombre': 'Encuentro de saberes', 'municipio': 'San José', 'tipo': 'artesania',
            'epoca': 'Todo el año', 'descripcion': 'Encuentro de ejemplo para compartir saberes artesanales de la comunidad.',
            'lugar': self.lugar.pk
        }
        datos_modelo = dict(self.datos)
        datos_modelo['lugar'] = self.lugar
        self.tradicion = Tradicion.objects.create(**datos_modelo)
        self.ruta = f'/api/tradiciones/{self.tradicion.pk}/'

    def test_pide_jwt(self):
        self.client.force_authenticate(None)
        for metodo, ruta in [
            ('get', '/api/tradiciones/'), ('post', '/api/tradiciones/'),
            ('get', self.ruta), ('put', self.ruta), ('patch', self.ruta), ('delete', self.ruta)
        ]:
            self.assertEqual(getattr(self.client, metodo)(ruta).status_code, 401)

    def test_crear_con_lugar(self):
        response = self.client.post('/api/tradiciones/', dict(self.datos, nombre='Taller de tejido'), format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['lugar_nombre'], self.lugar.nombre)
        self.assertEqual(Tradicion.objects.get(pk=response.data['id']).lugar_id, self.lugar.pk)

    def test_crear_sin_lugar(self):
        datos = dict(self.datos, nombre='Relatos de la comunidad', lugar=None, tipo='relato')
        response = self.client.post('/api/tradiciones/', datos, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.data['lugar'])
        self.assertIsNone(response.data['lugar_nombre'])

    def test_listar_y_consultar(self):
        self.assertEqual(len(self.client.get('/api/tradiciones/').data), 1)
        response = self.client.get(self.ruta)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['descripcion'], self.datos['descripcion'])

    def test_actualizar_y_quitar_vinculo(self):
        self.assertEqual(self.client.put(self.ruta, self.datos, format='json').status_code, 200)
        self.assertEqual(self.client.patch(self.ruta, {'epoca': 'Diciembre', 'lugar': None}, format='json').status_code, 200)
        self.tradicion.refresh_from_db()
        self.assertEqual(self.tradicion.epoca, 'Diciembre')
        self.assertIsNone(self.tradicion.lugar)

    def test_repetida_incluso_si_esta_inactiva(self):
        self.tradicion.activo = False
        self.tradicion.save()
        datos = dict(self.datos, nombre=self.datos['nombre'].upper())
        self.assertEqual(self.client.post('/api/tradiciones/', datos, format='json').status_code, 400)

    def test_regex_tipo_y_descripcion(self):
        for cambio in [
            {'nombre': '<script>'}, {'municipio': 'Pueblo123'}, {'tipo': 'otro'}, {'descripcion': 'Corta'},
            {'descripcion': 'x' * 2001}, {'nombre': ''}
        ]:
            response = self.client.post('/api/tradiciones/', dict(self.datos, **cambio), format='json')
            self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.post('/api/tradiciones/', {}, format='json').status_code, 400)

    def test_lugar_del_mismo_municipio(self):
        datos = dict(self.datos, nombre='Tradicion nueva', municipio='Otro municipio')
        self.assertEqual(self.client.post('/api/tradiciones/', datos, format='json').status_code, 400)
        self.assertEqual(self.client.patch(self.ruta, {'municipio': 'Otro municipio'}).status_code, 400)

    def test_lugar_inexistente_o_inactivo(self):
        self.assertEqual(self.client.post('/api/tradiciones/', dict(self.datos, lugar=99999), format='json').status_code, 400)
        self.lugar.activo = False
        self.lugar.save()
        datos = dict(self.datos, nombre='Tradicion nueva')
        self.assertEqual(self.client.post('/api/tradiciones/', datos, format='json').status_code, 400)

    def test_conservar_vinculo_historico(self):
        self.lugar.activo = False
        self.lugar.save()
        self.assertEqual(self.client.patch(self.ruta, {'epoca': 'Noviembre'}).status_code, 200)
        self.assertEqual(self.client.get(self.ruta).data['lugar_nombre'], self.lugar.nombre)

    def test_baja_logica_y_estado_protegido(self):
        self.assertEqual(self.client.patch(self.ruta, {'activo': False}).status_code, 200)
        self.tradicion.refresh_from_db()
        self.assertTrue(self.tradicion.activo)
        self.assertEqual(self.client.delete(self.ruta).status_code, 204)
        self.tradicion.refresh_from_db()
        self.assertFalse(self.tradicion.activo)
        self.assertEqual(self.client.get('/api/tradiciones/').data, [])
        self.assertEqual(len(self.client.get('/api/tradiciones/?incluir_inactivas=1').data), 1)
        self.assertEqual(self.client.patch(self.ruta, {'epoca': 'Diciembre'}).status_code, 400)

    def test_registro_no_existe(self):
        for metodo in ['get', 'put', 'patch', 'delete']:
            self.assertEqual(getattr(self.client, metodo)('/api/tradiciones/999999/').status_code, 404)
