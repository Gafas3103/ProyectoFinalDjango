from contextlib import nullcontext
from datetime import datetime, timedelta, timezone as zona
from decimal import Decimal
from types import SimpleNamespace
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from turismo.models import LugarCultural, EventoCultural, Reserva, Resena
from turismo.service.resenas_service import ResenasService

AHORA = datetime(2026, 12, 10, 12, 0, tzinfo=zona.utc)


# repositorio falso: permite probar las reglas sin base de datos
class RepositorioFalso:
    def __init__(self, reserva=None, existente=None):
        self.reserva = reserva
        self.existente = existente
        self.llamadas = []

    def transaccion(self):
        return nullcontext()

    def bloquear_reserva(self, id):
        return self.reserva

    def buscar_activa_de_reserva(self, reserva_id):
        return self.existente

    def crear(self, **data):
        self.llamadas.append(('crear', data))
        return data

    def actualizar(self, resena, calificacion, comentario):
        self.llamadas.append(('actualizar', calificacion, comentario))
        return resena

    def desactivar(self, resena):
        self.llamadas.append(('desactivar', resena))

    def buscar(self, id):
        return self.existente


def reserva_falsa(**cambios):
    evento = SimpleNamespace(fecha_hora=AHORA - timedelta(days=2))
    datos = dict(pk=5, usuario_id=7, activo=True, evento=evento)
    datos.update(cambios)
    return SimpleNamespace(**datos)


def resena_falsa(**cambios):
    datos = dict(pk=9, activo=True, reserva=reserva_falsa())
    datos.update(cambios)
    return SimpleNamespace(**datos)


def usuario_falso(id=7, staff=False):
    return SimpleNamespace(pk=id, is_staff=staff)


# pruebas unitarias aisladas del servicio
class ResenasServiceUnitTests(SimpleTestCase):
    def servicio(self, reserva=None, **opciones):
        self.reserva = reserva or reserva_falsa()
        self.repositorio = RepositorioFalso(self.reserva, **opciones)
        return ResenasService(self.repositorio, ahora=lambda: AHORA)

    def test_crea_la_resena_de_un_evento_ya_realizado(self):
        self.servicio().crear(usuario_falso(), self.reserva, 5, 'Una noche muy bonita.')
        accion, datos = self.repositorio.llamadas[0]
        self.assertEqual((accion, datos['calificacion']), ('crear', 5))

    def test_rechaza_una_reserva_de_otra_persona(self):
        with self.assertRaisesMessage(ValueError, 'entre las tuyas'):
            self.servicio().crear(usuario_falso(8), self.reserva, 4, 'Comentario de prueba.')
        self.assertEqual(self.repositorio.llamadas, [])

    def test_el_administrador_tampoco_resena_con_reservas_ajenas(self):
        with self.assertRaisesMessage(ValueError, 'entre las tuyas'):
            self.servicio().crear(usuario_falso(8, staff=True), self.reserva, 4, 'Comentario de prueba.')

    def test_rechaza_una_reserva_cancelada(self):
        with self.assertRaisesMessage(ValueError, 'reserva confirmada'):
            self.servicio(reserva_falsa(activo=False)).crear(usuario_falso(), self.reserva, 3, 'Comentario de prueba.')

    def test_rechaza_un_evento_que_aun_no_ocurre(self):
        futuro = SimpleNamespace(fecha_hora=AHORA + timedelta(minutes=1))
        with self.assertRaisesMessage(ValueError, 'aun no se realiza'):
            self.servicio(reserva_falsa(evento=futuro)).crear(usuario_falso(), self.reserva, 3, 'Comentario de prueba.')

    def test_rechaza_una_segunda_resena_vigente(self):
        with self.assertRaisesMessage(ValueError, 'Ya dejaste'):
            self.servicio(existente=resena_falsa()).crear(usuario_falso(), self.reserva, 3, 'Comentario de prueba.')

    def test_no_edita_una_resena_eliminada(self):
        with self.assertRaisesMessage(ValueError, 'eliminada'):
            self.servicio().actualizar(resena_falsa(activo=False), 4, 'Comentario nuevo.')
        self.assertEqual(self.repositorio.llamadas, [])

    def test_eliminar_dos_veces_solo_desactiva_una_vez(self):
        resena = resena_falsa()
        servicio = self.servicio()
        servicio.eliminar(resena)
        resena.activo = False
        servicio.eliminar(resena)
        self.assertEqual([llamada[0] for llamada in self.repositorio.llamadas], ['desactivar'])

    def test_solo_el_autor_o_el_administrador_modifica(self):
        servicio = self.servicio()
        resena = resena_falsa()
        self.assertTrue(servicio.es_autor_o_admin(resena, usuario_falso(7)))
        self.assertFalse(servicio.es_autor_o_admin(resena, usuario_falso(8)))
        self.assertTrue(servicio.es_autor_o_admin(resena, usuario_falso(8, staff=True)))

    def test_una_resena_eliminada_solo_la_ve_su_autor_o_un_administrador(self):
        servicio = self.servicio(existente=resena_falsa(activo=False))
        self.assertIsNotNone(servicio.buscar(9, usuario_falso(7)))
        self.assertIsNone(servicio.buscar(9, usuario_falso(8)))
        self.assertIsNotNone(servicio.buscar(9, usuario_falso(8, staff=True)))


# pruebas de la API
class ResenasApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        usuarios = get_user_model().objects
        cls.ana = usuarios.create_user('ana', password='PruebaAna2026!')
        cls.luis = usuarios.create_user('luis', password='PruebaLuis2026!')
        cls.admin = usuarios.create_user('admin', password='PruebaAdmin2026!', is_staff=True)

    def setUp(self):
        self.client.force_authenticate(self.ana)
        lugar = LugarCultural.objects.create(
            nombre='Casa de la Cultura', municipio='San José', descripcion='Lugar de ejemplo para comprobar las reseñas.')
        self.evento = EventoCultural.objects.create(
            nombre='Noche de relatos', descripcion='Evento de ejemplo para comprobar las reseñas.', lugar=lugar,
            fecha_hora=timezone.now() + timedelta(days=7), cupos_totales=10, precio=Decimal('0'))
        self.reserva_ana = Reserva.objects.create(evento=self.evento, usuario=self.ana, cantidad=2)
        self.reserva_luis = Reserva.objects.create(evento=self.evento, usuario=self.luis, cantidad=1)
        self.pasar_evento()

    # el evento pasa a ser un evento ya realizado
    def pasar_evento(self):
        EventoCultural.objects.filter(pk=self.evento.pk).update(fecha_hora=timezone.now() - timedelta(days=1))

    def cliente(self, usuario):
        cliente = APIClient()
        cliente.force_authenticate(usuario)
        return cliente

    # reserva puede ser un objeto o un valor suelto (para probar datos invalidos)
    def datos(self, **cambios):
        datos = {'reserva': self.reserva_ana.pk, 'calificacion': 5, 'comentario': 'Una noche inolvidable.'}
        datos.update(cambios)
        if hasattr(datos['reserva'], 'pk'):
            datos['reserva'] = datos['reserva'].pk
        return datos

    def resenar(self, cliente=None, **cambios):
        return (cliente or self.client).post('/api/resenas/', self.datos(**cambios), format='json')

    def test_pide_jwt(self):
        self.client.force_authenticate(None)
        for metodo, url in [('get', '/api/resenas/'), ('post', '/api/resenas/'), ('get', '/api/resenas/1/'),
                            ('patch', '/api/resenas/1/'), ('delete', '/api/resenas/1/')]:
            self.assertEqual(getattr(self.client, metodo)(url).status_code, 401)

    def test_crear_guarda_la_resena_de_quien_asistio(self):
        response = self.resenar()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['usuario_nombre'], 'ana')
        self.assertEqual(response.data['evento_nombre'], 'Noche de relatos')
        self.assertEqual(response.data['evento'], self.evento.pk)
        self.assertTrue(response.data['puede_editar'])
        self.assertTrue(Resena.objects.get(pk=response.data['id']).activo)

    def test_rechaza_datos_invalidos(self):
        for cambios in [{'calificacion': 0}, {'calificacion': 6}, {'calificacion': 'cinco'}, {'calificacion': None},
                        {'comentario': 'corto'}, {'comentario': '         '}, {'comentario': 'x' * 1001},
                        {'reserva': 9999}, {'reserva': None}, {'reserva': 'abc'}]:
            self.assertEqual(self.resenar(**cambios).status_code, 400, cambios)
        self.assertEqual(Resena.objects.count(), 0)

    def test_reserva_de_otra_persona_y_reserva_inexistente_dan_el_mismo_mensaje(self):
        ajena = self.resenar(reserva=self.reserva_luis)
        inexistente = self.resenar(reserva=SimpleNamespace(pk=9999))
        self.assertEqual(ajena.status_code, 400)
        self.assertEqual(inexistente.status_code, 400)
        self.assertIn('entre las tuyas', str(ajena.data))
        self.assertIn('entre las tuyas', str(inexistente.data))

    def test_no_permite_resenar_un_evento_futuro(self):
        EventoCultural.objects.filter(pk=self.evento.pk).update(fecha_hora=timezone.now() + timedelta(days=1))
        response = self.resenar()
        self.assertEqual(response.status_code, 400)
        self.assertIn('aun no se realiza', response.data['detail'])

    def test_no_permite_resenar_con_una_reserva_cancelada(self):
        Reserva.objects.filter(pk=self.reserva_ana.pk).update(activo=False, estado='cancelada')
        response = self.resenar()
        self.assertEqual(response.status_code, 400)
        self.assertIn('reserva confirmada', response.data['detail'])

    def test_una_resena_vigente_por_reserva(self):
        self.assertEqual(self.resenar().status_code, 201)
        self.assertEqual(self.resenar().status_code, 400)

    def test_puede_resenar_de_nuevo_despues_de_eliminar(self):
        id = self.resenar().data['id']
        self.assertEqual(self.client.delete(f'/api/resenas/{id}/').status_code, 204)
        self.assertEqual(self.resenar(calificacion=3).status_code, 201)

    def test_listar_es_publico_y_filtra_por_evento_y_autor(self):
        self.resenar()
        self.resenar(self.cliente(self.luis), reserva=self.reserva_luis, calificacion=3)
        luis = self.cliente(self.luis)
        self.assertEqual(len(luis.get('/api/resenas/').data), 2)
        self.assertEqual(len(luis.get(f'/api/resenas/?evento={self.evento.pk}').data), 2)
        self.assertEqual(len(luis.get('/api/resenas/?evento=9999').data), 0)
        propias = luis.get('/api/resenas/?mias=1').data
        self.assertEqual([r['usuario_nombre'] for r in propias], ['luis'])
        self.assertEqual([r['puede_editar'] for r in luis.get('/api/resenas/').data].count(True), 1)

    def test_filtro_de_evento_invalido(self):
        self.assertEqual(self.client.get('/api/resenas/?evento=abc').status_code, 400)

    def test_las_eliminadas_se_ocultan_y_solo_las_ve_su_autor_o_el_administrador(self):
        id = self.resenar().data['id']
        self.client.delete(f'/api/resenas/{id}/')
        luis = self.cliente(self.luis)
        self.assertEqual(len(self.client.get('/api/resenas/').data), 0)
        self.assertEqual(len(self.client.get('/api/resenas/?incluir_inactivas=1').data), 1)
        self.assertEqual(len(luis.get('/api/resenas/?incluir_inactivas=1').data), 0)
        self.assertEqual(len(self.cliente(self.admin).get('/api/resenas/?incluir_inactivas=1').data), 1)
        self.assertEqual(luis.get(f'/api/resenas/{id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/api/resenas/{id}/').status_code, 200)

    def test_actualizar_cambia_calificacion_y_comentario(self):
        id = self.resenar().data['id']
        response = self.client.patch(f'/api/resenas/{id}/', {'calificacion': 4, 'comentario': 'Muy bueno, aunque corto.'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual((response.data['calificacion'], response.data['comentario']), (4, 'Muy bueno, aunque corto.'))
        self.assertEqual(self.client.patch(f'/api/resenas/{id}/', {'calificacion': 9}, format='json').status_code, 400)

    def test_no_cambia_la_reserva_de_una_resena(self):
        id = self.resenar().data['id']
        response = self.client.patch(f'/api/resenas/{id}/', {'reserva': self.reserva_luis.pk}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Resena.objects.get(pk=id).reserva_id, self.reserva_ana.pk)

    def test_otra_persona_no_edita_ni_elimina(self):
        id = self.resenar().data['id']
        luis = self.cliente(self.luis)
        self.assertEqual(luis.patch(f'/api/resenas/{id}/', {'calificacion': 1}, format='json').status_code, 403)
        self.assertEqual(luis.delete(f'/api/resenas/{id}/').status_code, 403)
        self.assertEqual(Resena.objects.get(pk=id).calificacion, 5)
        self.assertTrue(Resena.objects.get(pk=id).activo)

    def test_el_administrador_puede_moderar(self):
        id = self.resenar().data['id']
        admin = self.cliente(self.admin)
        self.assertEqual(admin.patch(f'/api/resenas/{id}/', {'comentario': 'Comentario moderado.'}, format='json').status_code, 200)
        self.assertEqual(admin.delete(f'/api/resenas/{id}/').status_code, 204)
        self.assertFalse(Resena.objects.get(pk=id).activo)

    def test_eliminar_conserva_el_registro_y_repetirlo_es_seguro(self):
        id = self.resenar().data['id']
        self.assertEqual(self.client.delete(f'/api/resenas/{id}/').status_code, 204)
        self.assertEqual(self.client.delete(f'/api/resenas/{id}/').status_code, 204)
        self.assertEqual(Resena.objects.filter(pk=id, activo=False).count(), 1)

    def test_no_edita_una_resena_eliminada(self):
        id = self.resenar().data['id']
        self.client.delete(f'/api/resenas/{id}/')
        self.assertEqual(self.client.patch(f'/api/resenas/{id}/', {'calificacion': 2}, format='json').status_code, 400)

    def test_resena_inexistente(self):
        for metodo in ['get', 'patch', 'delete']:
            self.assertEqual(getattr(self.client, metodo)('/api/resenas/9999/').status_code, 404)
