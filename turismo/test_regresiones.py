from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from turismo.models import LugarCultural, Tradicion


# errores encontrados en la revision
class RegresionesTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user('revision', password='ClaveRevision2026!')

    def setUp(self):
        self.client.force_authenticate(self.usuario)
        self.datos_lugar = {
            'nombre': 'Salón Cultural', 'municipio': 'San José',
            'descripcion': 'Lugar de ejemplo para comprobar las reglas del proyecto.'
        }
        self.lugar = LugarCultural.objects.create(**self.datos_lugar)
        self.datos_tradicion = {
            'nombre': 'Día del Tejido', 'municipio': 'San José', 'tipo': 'artesania',
            'descripcion': 'Tradicion de ejemplo para comprobar las reglas del proyecto.', 'lugar': self.lugar.pk
        }
        self.tradicion = Tradicion.objects.create(**dict(self.datos_tradicion, lugar=self.lugar))
        self.ruta = f'/api/lugares/{self.lugar.pk}/'

    def test_lugar_repetido_con_tildes_y_mayusculas(self):
        datos = dict(self.datos_lugar, nombre='SALÓN CULTURAL', municipio='SAN JOSÉ')
        self.assertEqual(self.client.post('/api/lugares/', datos).status_code, 400)

    def test_tradicion_repetida_con_tildes_y_mayusculas(self):
        datos = dict(self.datos_tradicion, nombre='DÍA DEL TEJIDO', municipio='SAN JOSÉ')
        self.assertEqual(self.client.post('/api/tradiciones/', datos).status_code, 400)

    def test_lugar_repetido_con_espacios_extra(self):
        datos = dict(self.datos_lugar, nombre='Salón   Cultural')
        self.assertEqual(self.client.post('/api/lugares/', datos).status_code, 400)

    def test_tradicion_repetida_con_espacios_extra(self):
        datos = dict(self.datos_tradicion, nombre='Día  del Tejido')
        self.assertEqual(self.client.post('/api/tradiciones/', datos).status_code, 400)

    def test_no_cambiar_municipio_de_lugar_con_tradicion(self):
        self.assertEqual(self.client.patch(self.ruta, {'municipio': 'Otro municipio'}).status_code, 400)
        self.lugar.refresh_from_db()
        self.assertEqual(self.lugar.municipio, 'San José')

    def test_vinculo_inactivo_tambien_se_conserva(self):
        self.tradicion.activo = False
        self.tradicion.save()
        self.assertEqual(self.client.patch(self.ruta, {'municipio': 'Otro municipio'}).status_code, 400)

    def test_se_puede_cambiar_solo_mayusculas(self):
        self.assertEqual(self.client.patch(self.ruta, {'municipio': 'SAN JOSÉ'}).status_code, 200)

    def test_cambiar_municipio_de_lugar_sin_vinculos(self):
        otro = LugarCultural.objects.create(**dict(self.datos_lugar, nombre='Otro lugar'))
        self.assertEqual(self.client.patch(f'/api/lugares/{otro.pk}/', {'municipio': 'Otro municipio'}).status_code, 200)

    def test_admin_no_permite_borrar_fisicamente(self):
        administrador = get_user_model().objects.create_superuser('admin_revision', password='ClaveRevision2026!')
        self.client.force_login(administrador)
        libre = LugarCultural.objects.create(**dict(self.datos_lugar, nombre='Lugar sin vinculos'))
        for modelo, objeto in [('tradicion', self.tradicion), ('lugarcultural', libre)]:
            with self.subTest(modelo=modelo):
                response = self.client.post(f'/admin/turismo/{modelo}/{objeto.pk}/delete/', {'post': 'yes'})
                self.assertEqual(response.status_code, 403)
                self.assertTrue(type(objeto).objects.filter(pk=objeto.pk).exists())
