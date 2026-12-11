import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone as zona
from decimal import Decimal
from types import SimpleNamespace
from django.contrib.auth import get_user_model
from django.db import connection
from django.test import SimpleTestCase, TransactionTestCase, skipUnlessDBFeature
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from turismo.models import LugarCultural, EventoCultural, Reserva
from turismo.service.reservas_service import ReservasService

AHORA = datetime(2026, 12, 10, 12, 0, tzinfo=zona.utc)


# repositorio falso: permite probar las reglas sin base de datos
class RepositorioFalso:
    def __init__(self, evento, ocupados=0, existente=None):
        self.evento = evento
        self.ocupados = ocupados
        self.existente = existente
        self.llamadas = []

    def transaccion(self):
        return nullcontext()

    def bloquear_evento(self, id):
        return self.evento

    def buscar_activa(self, usuario_id, evento_id):
        return self.existente

    def cupos_ocupados(self, evento):
        return self.ocupados

    def crear(self, **data):
        self.llamadas.append(('crear', data))
        return data

    def actualizar_cantidad(self, reserva, cantidad):
        self.llamadas.append(('actualizar', cantidad))
        return reserva

    def cancelar(self, reserva):
        self.llamadas.append(('cancelar', reserva))

    def buscar(self, id):
        return self.existente


def evento_falso(**cambios):
    datos = dict(pk=1, activo=True, fecha_hora=AHORA + timedelta(days=3), cupos_totales=10)
    datos.update(cambios)
    return SimpleNamespace(**datos)


def reserva_falsa(**cambios):
    datos = dict(pk=5, evento_id=1, usuario_id=7, cantidad=4, activo=True)
    datos.update(cambios)
    return SimpleNamespace(**datos)


# pruebas unitarias aisladas del servicio
class ReservasServiceUnitTests(SimpleTestCase):
    def servicio(self, evento=None, **opciones):
        self.evento = evento or evento_falso()
        self.repositorio = RepositorioFalso(self.evento, **opciones)
        return ReservasService(self.repositorio, ahora=lambda: AHORA)

    def usuario(self, id=7, staff=False):
        return SimpleNamespace(pk=id, is_staff=staff)

    def test_reserva_con_cupos_suficientes(self):
        self.servicio(ocupados=4).crear(self.usuario(), self.evento, 6)
        self.assertEqual(self.repositorio.llamadas[0][1]['cantidad'], 6)

    def test_rechaza_mas_cupos_de_los_disponibles(self):
        with self.assertRaisesMessage(ValueError, 'quedan 3'):
            self.servicio(ocupados=7).crear(self.usuario(), self.evento, 4)
        self.assertEqual(self.repositorio.llamadas, [])

    def test_evento_agotado(self):
        with self.assertRaisesMessage(ValueError, 'quedan 0'):
            self.servicio(ocupados=10).crear(self.usuario(), self.evento, 1)

    def test_rechaza_evento_inactivo(self):
        with self.assertRaisesMessage(ValueError, 'inactivo'):
            self.servicio(evento_falso(activo=False)).crear(self.usuario(), self.evento, 1)

    def test_rechaza_evento_que_ya_paso(self):
        with self.assertRaisesMessage(ValueError, 'ya se realizo'):
            self.servicio(evento_falso(fecha_hora=AHORA - timedelta(minutes=1))).crear(self.usuario(), self.evento, 1)

    def test_rechaza_segunda_reserva_del_mismo_evento(self):
        with self.assertRaisesMessage(ValueError, 'Ya tienes una reserva'):
            self.servicio(existente=reserva_falsa()).crear(self.usuario(), self.evento, 1)

    def test_cambiar_cantidad_descuenta_los_cupos_propios(self):
        reserva = reserva_falsa(cantidad=4)
        servicio = self.servicio(ocupados=9, existente=reserva)
        servicio.actualizar(reserva, self.evento, 5)
        with self.assertRaisesMessage(ValueError, 'quedan 5'):
            servicio.actualizar(reserva, self.evento, 6)

    def test_no_cambia_el_evento_de_una_reserva(self):
        with self.assertRaisesMessage(ValueError, 'No puedes cambiar el evento'):
            self.servicio().actualizar(reserva_falsa(), evento_falso(pk=2), 1)

    def test_no_edita_una_reserva_cancelada(self):
        with self.assertRaisesMessage(ValueError, 'cancelada'):
            self.servicio().actualizar(reserva_falsa(activo=False), self.evento, 1)

    def test_cancelar_dos_veces_solo_cancela_una_vez(self):
        reserva = reserva_falsa()
        servicio = self.servicio()
        servicio.cancelar(reserva)
        reserva.activo = False
        servicio.cancelar(reserva)
        self.assertEqual([llamada[0] for llamada in self.repositorio.llamadas], ['cancelar'])

    def test_no_cancela_una_reserva_de_un_evento_realizado(self):
        with self.assertRaisesMessage(ValueError, 'ya se realizo'):
            self.servicio(evento_falso(fecha_hora=AHORA - timedelta(days=1))).cancelar(reserva_falsa())

    def test_solo_el_dueno_o_el_administrador_ve_la_reserva(self):
        servicio = self.servicio(existente=reserva_falsa(usuario_id=7))
        self.assertIsNotNone(servicio.buscar(5, self.usuario(7)))
        self.assertIsNone(servicio.buscar(5, self.usuario(8)))
        self.assertIsNotNone(servicio.buscar(5, self.usuario(8, staff=True)))


# pruebas de la API
class ReservasApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        usuarios = get_user_model().objects
        cls.ana = usuarios.create_user('ana', password='PruebaAna2026!')
        cls.luis = usuarios.create_user('luis', password='PruebaLuis2026!')
        cls.admin = usuarios.create_user('admin', password='PruebaAdmin2026!', is_staff=True)

    def setUp(self):
        self.client.force_authenticate(self.ana)
        lugar = LugarCultural.objects.create(
            nombre='Casa de la Cultura', municipio='San José', descripcion='Lugar de ejemplo para comprobar las reservas.')
        self.evento = EventoCultural.objects.create(
            nombre='Noche de relatos', descripcion='Evento de ejemplo para comprobar las reservas de cupos.', lugar=lugar,
            fecha_hora=timezone.now() + timedelta(days=7), cupos_totales=10, precio=Decimal('15000'))

    def reservar(self, cantidad=2, cliente=None, evento=None):
        return (cliente or self.client).post('/api/reservas/', {'evento': (evento or self.evento).pk, 'cantidad': cantidad}, format='json')

    def cliente(self, usuario):
        cliente = APIClient()
        cliente.force_authenticate(usuario)
        return cliente

    def cupos(self):
        return self.client.get(f'/api/eventos/{self.evento.pk}/').data['cupos_disponibles']

    def test_pide_jwt(self):
        self.client.force_authenticate(None)
        for metodo, url in [('get', '/api/reservas/'), ('post', '/api/reservas/'), ('get', '/api/reservas/1/'),
                            ('patch', '/api/reservas/1/'), ('delete', '/api/reservas/1/')]:
            self.assertEqual(getattr(self.client, metodo)(url).status_code, 401)

    def test_crear_toma_el_usuario_de_la_sesion(self):
        response = self.client.post('/api/reservas/', {'evento': self.evento.pk, 'cantidad': 3, 'usuario': self.luis.pk}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['usuario_nombre'], 'ana')
        self.assertEqual(response.data['estado'], 'confirmada')
        self.assertEqual(response.data['total'], '45000.00')
        self.assertEqual(self.cupos(), 7)

    def test_rechaza_datos_invalidos(self):
        for datos in [{'cantidad': 0}, {'cantidad': 11}, {'cantidad': 'dos'}, {'evento': 9999}, {'evento': None}, {'cantidad': None}]:
            self.assertEqual(self.client.post('/api/reservas/', dict({'evento': self.evento.pk, 'cantidad': 1}, **datos), format='json').status_code, 400, datos)

    def test_no_permite_sobrecupo(self):
        self.assertEqual(self.reservar(8).status_code, 201)
        response = self.reservar(3, self.cliente(self.luis))
        self.assertEqual(response.status_code, 400)
        self.assertIn('quedan 2', response.data['detail'])
        self.assertEqual(self.reservar(2, self.cliente(self.luis)).status_code, 201)
        self.assertEqual(self.cupos(), 0)
        self.assertEqual(self.reservar(1, self.cliente(self.admin)).status_code, 400)

    def test_una_reserva_confirmada_por_persona_y_evento(self):
        self.reservar(1)
        self.assertEqual(self.reservar(1).status_code, 400)

    def test_rechaza_evento_inactivo_o_pasado(self):
        EventoCultural.objects.filter(pk=self.evento.pk).update(fecha_hora=timezone.now() - timedelta(hours=1))
        self.assertEqual(self.reservar(1).status_code, 400)
        EventoCultural.objects.filter(pk=self.evento.pk).update(fecha_hora=timezone.now() + timedelta(days=1), activo=False)
        self.assertEqual(self.reservar(1).status_code, 400)

    def test_cancelar_libera_los_cupos_una_sola_vez(self):
        reserva = self.reservar(4).data['id']
        self.reservar(3, self.cliente(self.luis))
        self.assertEqual(self.cupos(), 3)
        self.assertEqual(self.client.delete(f'/api/reservas/{reserva}/').status_code, 204)
        self.assertEqual(self.cupos(), 7)
        self.assertEqual(self.client.delete(f'/api/reservas/{reserva}/').status_code, 204)
        self.assertEqual(self.cupos(), 7)
        cancelada = Reserva.objects.get(pk=reserva)
        self.assertEqual((cancelada.estado, cancelada.activo), ('cancelada', False))

    def test_listar_oculta_canceladas_y_ajenas(self):
        propia = self.reservar(1).data['id']
        self.reservar(1, self.cliente(self.luis))
        self.client.delete(f'/api/reservas/{propia}/')
        self.assertEqual(len(self.client.get('/api/reservas/').data), 0)
        self.assertEqual(len(self.client.get('/api/reservas/?incluir_canceladas=1').data), 1)
        self.assertEqual(len(self.cliente(self.admin).get('/api/reservas/').data), 1)

    def test_nadie_toca_la_reserva_de_otra_persona(self):
        reserva = self.reservar(2).data['id']
        luis = self.cliente(self.luis)
        for metodo in ['get', 'delete']:
            self.assertEqual(getattr(luis, metodo)(f'/api/reservas/{reserva}/').status_code, 404)
        self.assertEqual(luis.patch(f'/api/reservas/{reserva}/', {'cantidad': 1}, format='json').status_code, 404)
        self.assertEqual(self.cupos(), 8)

    def test_el_administrador_puede_gestionar_cualquier_reserva(self):
        reserva = self.reservar(2).data['id']
        admin = self.cliente(self.admin)
        self.assertEqual(admin.get(f'/api/reservas/{reserva}/').status_code, 200)
        self.assertEqual(admin.delete(f'/api/reservas/{reserva}/').status_code, 204)
        self.assertEqual(self.cupos(), 10)

    def test_cambiar_cantidad_revisa_los_cupos(self):
        reserva = self.reservar(4).data['id']
        self.reservar(5, self.cliente(self.luis))
        url = f'/api/reservas/{reserva}/'
        self.assertEqual(self.client.patch(url, {'cantidad': 5}, format='json').status_code, 200)
        self.assertEqual(self.client.patch(url, {'cantidad': 6}, format='json').status_code, 400)
        self.assertEqual(self.cupos(), 0)
        self.assertEqual(self.client.put(url, {'evento': self.evento.pk, 'cantidad': 1}, format='json').status_code, 200)
        self.assertEqual(self.cupos(), 4)

    def test_no_cambia_el_evento_ni_edita_canceladas(self):
        otro = EventoCultural.objects.create(
            nombre='Otro evento', descripcion='Otro evento de ejemplo para comprobar las reservas.', lugar=self.evento.lugar,
            fecha_hora=timezone.now() + timedelta(days=9), cupos_totales=5, precio=Decimal('0'))
        reserva = self.reservar(1).data['id']
        url = f'/api/reservas/{reserva}/'
        self.assertEqual(self.client.patch(url, {'evento': otro.pk}, format='json').status_code, 400)
        self.client.delete(url)
        self.assertEqual(self.client.patch(url, {'cantidad': 2}, format='json').status_code, 400)

    def test_evento_con_reservas_no_se_desactiva_ni_baja_sus_cupos(self):
        reserva = self.reservar(6).data['id']
        url = f'/api/eventos/{self.evento.pk}/'
        self.assertEqual(self.client.delete(url).status_code, 400)
        self.assertEqual(self.client.patch(url, {'cupos_totales': 5}, format='json').status_code, 400)
        self.assertEqual(self.client.patch(url, {'cupos_totales': 6}, format='json').status_code, 200)
        self.client.delete(f'/api/reservas/{reserva}/')
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_pantalla_y_menu(self):
        self.assertContains(self.client.get('/reservas/'), 'Reservas')
        self.assertContains(self.client.get('/'), 'href="/reservas/"')


# solo se ejecuta con una base que bloquee filas (PostgreSQL); con SQLite se omite
@skipUnlessDBFeature('has_select_for_update')
class ReservasSimultaneasTests(TransactionTestCase):
    def test_solicitudes_simultaneas_no_superan_los_cupos(self):
        usuarios = [get_user_model().objects.create_user(f'u{n}', password='PruebaSim2026!') for n in range(12)]
        lugar = LugarCultural.objects.create(nombre='Plaza', municipio='San José', descripcion='Lugar de ejemplo para la prueba simultanea.')
        evento = EventoCultural.objects.create(
            nombre='Evento con pocos cupos', descripcion='Evento de ejemplo para la prueba de reservas simultaneas.', lugar=lugar,
            fecha_hora=timezone.now() + timedelta(days=2), cupos_totales=5, precio=Decimal('0'))
        salida = threading.Barrier(len(usuarios))

        def reservar(usuario):
            try:
                cliente = APIClient()
                cliente.force_authenticate(usuario)
                # todos esperan aqui antes de pedir el mismo cupo
                salida.wait(timeout=15)
                return cliente.post('/api/reservas/', {'evento': evento.pk, 'cantidad': 1}, format='json').status_code
            finally:
                connection.close()

        # map tambien comunica los errores de cada hilo a la prueba
        with ThreadPoolExecutor(max_workers=len(usuarios)) as hilos:
            resultados = list(hilos.map(reservar, usuarios, timeout=45))
        self.assertEqual(len(resultados), 12)
        self.assertEqual(resultados.count(201), 5)
        self.assertEqual(resultados.count(400), 7)
        self.assertEqual(Reserva.objects.filter(evento=evento, activo=True).count(), 5)
