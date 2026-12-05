from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from turismo.models import LugarCultural
from turismo.service.lugares_service import LugaresService


# pruebas
class LugaresTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user('visitante', password='PruebaCultural2026!')

    def setUp(self):
        self.client.force_authenticate(self.usuario)
        self.datos = {
            'nombre': 'Casa de la Cultura', 'municipio': 'Municipio de ejemplo',
            'direccion': 'Calle 1', 'descripcion': 'Espacio cultural para conocer las tradiciones de la comunidad.'
        }
        self.lugar = LugarCultural.objects.create(**self.datos)
        self.ruta = f'/api/lugares/{self.lugar.pk}/'

    def test_requiere_autenticacion(self):
        self.client.force_authenticate(None)
        for metodo, ruta in [
            ('get', '/api/lugares/'), ('post', '/api/lugares/'),
            ('get', self.ruta), ('put', self.ruta), ('patch', self.ruta), ('delete', self.ruta)
        ]:
            self.assertEqual(getattr(self.client, metodo)(ruta).status_code, 401)

    def test_login_jwt(self):
        self.client.force_authenticate(None)
        response = self.client.post('/api/token/', {'username': 'visitante', 'password': 'PruebaCultural2026!'})
        self.assertEqual(response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + response.data['access'])
        self.assertEqual(self.client.get('/api/lugares/').status_code, 200)

    def test_crear_lugar(self):
        datos = dict(self.datos, nombre='Museo Comunitario')
        response = self.client.post('/api/lugares/', datos)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(LugarCultural.objects.get(pk=response.data['id']).nombre, 'Museo Comunitario')

    def test_listado_oculta_inactivos(self):
        LugarCultural.objects.create(**dict(self.datos, nombre='Lugar inactivo', activo=False))
        self.assertEqual(len(self.client.get('/api/lugares/').data), 1)
        self.assertEqual(len(self.client.get('/api/lugares/?incluir_inactivos=1').data), 2)

    def test_consultar_detalle(self):
        response = self.client.get(self.ruta)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['descripcion'], self.datos['descripcion'])

    def test_actualizar_sin_duplicarse(self):
        datos = dict(self.datos, direccion='Calle 2')
        self.assertEqual(self.client.put(self.ruta, datos).status_code, 200)
        self.lugar.refresh_from_db()
        self.assertEqual(self.lugar.direccion, 'Calle 2')
        self.assertEqual(self.client.patch(self.ruta, {'direccion': ''}).status_code, 200)

    def test_rechaza_duplicado(self):
        datos = dict(self.datos, nombre=self.datos['nombre'].upper())
        self.assertEqual(self.client.post('/api/lugares/', datos).status_code, 400)
        otro = LugarCultural.objects.create(**dict(self.datos, nombre='Museo'))
        self.assertEqual(self.client.patch(f'/api/lugares/{otro.pk}/', {'nombre': self.lugar.nombre}).status_code, 400)

    def test_nombre_y_municipio_con_regex(self):
        for cambios in [{'nombre': '<script>alert(1)</script>'}, {'municipio': 'Municipio 123'}]:
            response = self.client.post('/api/lugares/', dict(self.datos, **cambios))
            self.assertEqual(response.status_code, 400)
        datos = dict(self.datos, nombre='Museo de la Memoria', municipio='San José')
        self.assertEqual(self.client.post('/api/lugares/', datos).status_code, 201)

    def test_descripcion_y_obligatorios(self):
        self.assertEqual(self.client.post('/api/lugares/', {}).status_code, 400)
        for descripcion in ['Muy corta', 'x' * 2001]:
            self.assertEqual(self.client.post('/api/lugares/', dict(self.datos, descripcion=descripcion)).status_code, 400)

    def test_baja_logica_y_estado_protegido(self):
        self.assertEqual(self.client.patch(self.ruta, {'activo': False}).status_code, 200)
        self.lugar.refresh_from_db()
        self.assertTrue(self.lugar.activo)
        self.assertEqual(self.client.delete(self.ruta).status_code, 204)
        self.lugar.refresh_from_db()
        self.assertFalse(self.lugar.activo)
        self.assertEqual(self.client.get(self.ruta).status_code, 200)
        self.assertEqual(self.client.patch(self.ruta, {'nombre': 'Cambio'}).status_code, 400)

    def test_registro_no_existe(self):
        for metodo in ['get', 'put', 'patch', 'delete']:
            self.assertEqual(getattr(self.client, metodo)('/api/lugares/999999/').status_code, 404)

    def test_servicio_conserva_inactivo_y_evitar_repetido(self):
        servicio = LugaresService()
        servicio.desactivar(self.lugar)
        with self.assertRaises(ValueError):
            servicio.crear(**self.datos)
        with self.assertRaises(ValueError):
            servicio.actualizar(self.lugar, nombre='Otro nombre')
        self.assertTrue(LugarCultural.objects.filter(pk=self.lugar.pk, activo=False).exists())
