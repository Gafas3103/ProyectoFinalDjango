from datetime import datetime, timedelta, timezone as zona
from decimal import Decimal
from types import SimpleNamespace
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase
from django.utils import timezone
from rest_framework.test import APITestCase
from turismo.models import LugarCultural, Tradicion, EventoCultural, RutaCultural, ParadaRuta
from turismo.service.eventos_service import EventosService

AHORA = datetime(2026, 12, 10, 12, 0, tzinfo=zona.utc)


# repositorio falso: permite probar las reglas sin base de datos
class RepositorioFalso:
    def __init__(self, repetido=False, ocupados=0):
        self.repetido = repetido
        self.ocupados = ocupados
        self.guardado = None

    def buscar_repetido(self, nombre, lugar_id, fecha_hora, excluir_id=None):
        return self.repetido

    def cupos_ocupados(self, evento):
        return self.ocupados

    def crear(self, **data):
        self.guardado = data
        return data

    def actualizar(self, evento, **data):
        self.guardado = data
        return evento


def lugar_falso(id=1, municipio='San José', activo=True):
    return SimpleNamespace(pk=id, nombre=f'Lugar {id}', municipio=municipio, activo=activo)


def tradicion_falsa(id=1, municipio='San José', activo=True):
    return SimpleNamespace(pk=id, nombre=f'Tradicion {id}', municipio=municipio, activo=activo)


def evento_falso(**cambios):
    datos = dict(pk=1, nombre='Noche de relatos', lugar=lugar_falso(), lugar_id=1, tradicion=None, tradicion_id=None,
                 fecha_hora=AHORA + timedelta(days=5), cupos_totales=40, activo=True)
    datos.update(cambios)
    return SimpleNamespace(**datos)


# pruebas unitarias aisladas del servicio
class EventosServiceUnitTests(SimpleTestCase):
    def servicio(self, **opciones):
        self.repositorio = RepositorioFalso(**opciones)
        return EventosService(self.repositorio, ahora=lambda: AHORA)

    def datos(self, **cambios):
        return dict({'nombre': 'Noche de relatos', 'lugar': lugar_falso(), 'tradicion': None,
                     'fecha_hora': AHORA + timedelta(days=3), 'cupos_totales': 30, 'precio': Decimal('0')}, **cambios)

    def test_programa_un_evento_futuro(self):
        self.servicio().crear(**self.datos())
        self.assertEqual(self.repositorio.guardado['cupos_totales'], 30)

    def test_rechaza_fecha_pasada_o_actual(self):
        for fecha in [AHORA - timedelta(minutes=1), AHORA]:
            with self.assertRaisesMessage(ValueError, 'futuras'):
                self.servicio().crear(**self.datos(fecha_hora=fecha))

    def test_rechaza_evento_repetido(self):
        with self.assertRaisesMessage(ValueError, 'Ya existe ese evento'):
            self.servicio(repetido=True).crear(**self.datos())

    def test_rechaza_lugar_inactivo_nuevo(self):
        with self.assertRaisesMessage(ValueError, 'lugar activo'):
            self.servicio().crear(**self.datos(lugar=lugar_falso(activo=False)))

    def test_rechaza_tradicion_de_otro_municipio(self):
        with self.assertRaisesMessage(ValueError, 'mismo municipio'):
            self.servicio().crear(**self.datos(tradicion=tradicion_falsa(municipio='Otro lugar')))

    def test_rechaza_tradicion_inactiva_nueva(self):
        with self.assertRaisesMessage(ValueError, 'tradicion activa'):
            self.servicio().crear(**self.datos(tradicion=tradicion_falsa(activo=False)))

    def test_municipio_de_tradicion_ignora_mayusculas(self):
        self.servicio().crear(**self.datos(tradicion=tradicion_falsa(municipio='SAN  JOSÉ')))
        self.assertIsNotNone(self.repositorio.guardado)

    def test_no_edita_un_evento_inactivo(self):
        with self.assertRaisesMessage(ValueError, 'inactivo'):
            self.servicio().actualizar(evento_falso(activo=False), nombre='Otro')

    def test_editar_sin_cambiar_fecha_permite_evento_ya_realizado(self):
        pasado = evento_falso(fecha_hora=AHORA - timedelta(days=2))
        self.servicio().actualizar(pasado, nombre='Noche de relatos y musica')
        self.assertEqual(self.repositorio.guardado['nombre'], 'Noche de relatos y musica')

    def test_cambiar_la_fecha_exige_futuro(self):
        with self.assertRaisesMessage(ValueError, 'futuras'):
            self.servicio().actualizar(evento_falso(), fecha_hora=AHORA - timedelta(days=1))

    def test_no_reduce_cupos_por_debajo_de_los_ocupados(self):
        servicio = self.servicio(ocupados=25)
        with self.assertRaisesMessage(ValueError, 'menos cupos'):
            servicio.actualizar(evento_falso(), cupos_totales=24)
        servicio.actualizar(evento_falso(), cupos_totales=25)
        self.assertEqual(self.repositorio.guardado['cupos_totales'], 25)

    def test_conserva_lugar_inactivo_que_ya_tenia(self):
        inactivo = lugar_falso(activo=False)
        self.servicio().actualizar(evento_falso(lugar=inactivo), nombre='Noche de relatos 2')
        self.assertIsNotNone(self.repositorio.guardado)


# pruebas de la API
class EventosApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user('eventos', password='PruebaEventos2026!')

    def setUp(self):
        self.client.force_authenticate(self.usuario)
        texto = 'Lugar de ejemplo para comprobar los eventos culturales.'
        self.lugar = LugarCultural.objects.create(nombre='Casa de la Cultura', municipio='San José', descripcion=texto)
        self.otro_lugar = LugarCultural.objects.create(nombre='Museo Comunitario', municipio='San José', descripcion=texto)
        self.tradicion = Tradicion.objects.create(
            nombre='Relatos de la comunidad', municipio='San José', tipo='relato', lugar=self.lugar,
            descripcion='Tradicion de ejemplo para comprobar los eventos culturales.')
        self.futuro = (timezone.now() + timedelta(days=10)).replace(microsecond=0)
        self.datos = {
            'nombre': 'Noche de relatos', 'descripcion': 'Encuentro de ejemplo para compartir relatos de la comunidad.',
            'lugar': self.lugar.pk, 'tradicion': self.tradicion.pk, 'fecha_hora': self.futuro.isoformat(),
            'cupos_totales': 40, 'precio': '15000.00'
        }
        self.evento = EventoCultural.objects.create(**dict(
            self.datos, lugar=self.lugar, tradicion=self.tradicion, fecha_hora=self.futuro, precio=Decimal('15000')))
        self.url = f'/api/eventos/{self.evento.pk}/'

    def test_pide_jwt(self):
        self.client.force_authenticate(None)
        for metodo, url in [('get', '/api/eventos/'), ('post', '/api/eventos/'), ('get', self.url),
                            ('put', self.url), ('patch', self.url), ('delete', self.url)]:
            self.assertEqual(getattr(self.client, metodo)(url).status_code, 401)

    def test_crear_devuelve_cupos_y_nombres(self):
        response = self.client.post('/api/eventos/', dict(self.datos, nombre='Taller de memoria', tradicion=None), format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['lugar_nombre'], 'Casa de la Cultura')
        self.assertIsNone(response.data['tradicion_nombre'])
        self.assertEqual(response.data['cupos_disponibles'], 40)
        self.assertFalse(response.data['realizado'])

    def test_listar_y_consultar(self):
        self.assertEqual(len(self.client.get('/api/eventos/').data), 1)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['tradicion_nombre'], 'Relatos de la comunidad')
        self.assertEqual(response.data['precio'], '15000.00')

    def test_consultar_inexistente(self):
        self.assertEqual(self.client.get('/api/eventos/9999/').status_code, 404)

    def test_rechaza_datos_invalidos(self):
        for cambios in [{'cupos_totales': 0}, {'cupos_totales': 10001}, {'precio': '-1'}, {'nombre': '@@'},
                        {'descripcion': 'corta'}, {'lugar': 9999}, {'fecha_hora': 'no es fecha'}, {'fecha_hora': None}]:
            datos = dict(self.datos, **dict({'nombre': 'Evento nuevo'}, **cambios))
            self.assertEqual(self.client.post('/api/eventos/', datos, format='json').status_code, 400, cambios)

    def test_rechaza_fecha_pasada(self):
        pasado = (timezone.now() - timedelta(days=1)).isoformat()
        response = self.client.post('/api/eventos/', dict(self.datos, nombre='Evento viejo', fecha_hora=pasado), format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('futuras', response.data['detail'])

    def test_rechaza_evento_repetido(self):
        self.assertEqual(self.client.post('/api/eventos/', dict(self.datos, nombre='NOCHE  DE RELATOS'), format='json').status_code, 400)

    def test_rechaza_lugar_inactivo_y_tradicion_de_otro_municipio(self):
        self.otro_lugar.activo = False
        self.otro_lugar.save()
        datos = dict(self.datos, nombre='Evento nuevo', lugar=self.otro_lugar.pk, tradicion=None)
        self.assertEqual(self.client.post('/api/eventos/', datos, format='json').status_code, 400)
        lejos = LugarCultural.objects.create(nombre='Plaza', municipio='Otro lugar', descripcion='Lugar de otro municipio para probar.')
        datos = dict(self.datos, nombre='Evento nuevo', lugar=lejos.pk)
        self.assertEqual(self.client.post('/api/eventos/', datos, format='json').status_code, 400)

    def test_actualizar_y_patch(self):
        response = self.client.put(self.url, dict(self.datos, cupos_totales=60, precio='0'), format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['cupos_disponibles'], 60)
        self.assertEqual(self.client.patch(self.url, {'tradicion': None}, format='json').status_code, 200)
        self.evento.refresh_from_db()
        self.assertIsNone(self.evento.tradicion)
        self.assertEqual(self.evento.precio, Decimal('0'))

    def test_desactivar_conserva_el_registro(self):
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertTrue(EventoCultural.objects.filter(pk=self.evento.pk, activo=False).exists())
        self.assertEqual(len(self.client.get('/api/eventos/').data), 0)
        self.assertEqual(len(self.client.get('/api/eventos/?incluir_inactivos=1').data), 1)
        self.assertEqual(self.client.put(self.url, self.datos, format='json').status_code, 400)

    def test_evento_realizado_se_puede_corregir_sin_cambiar_la_fecha(self):
        EventoCultural.objects.filter(pk=self.evento.pk).update(fecha_hora=timezone.now() - timedelta(days=3))
        self.assertTrue(self.client.get(self.url).data['realizado'])
        self.assertEqual(self.client.patch(self.url, {'precio': '5000'}, format='json').status_code, 200)

    def test_lugar_y_tradicion_con_eventos_no_cambian_de_municipio(self):
        self.client.post('/api/eventos/', dict(self.datos, nombre='Evento en el museo', lugar=self.otro_lugar.pk, tradicion=None), format='json')
        response = self.client.patch(f'/api/lugares/{self.otro_lugar.pk}/', {'municipio': 'Otro lugar'}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('eventos', response.data['detail'])
        response = self.client.patch(f'/api/tradiciones/{self.tradicion.pk}/', {'municipio': 'Otro lugar', 'lugar': None}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('eventos', response.data['detail'])

    def test_pantalla_y_menu(self):
        self.assertContains(self.client.get('/eventos/'), 'Eventos culturales')
        self.assertContains(self.client.get('/'), 'href="/eventos/"')
