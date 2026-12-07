from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from django.test import SimpleTestCase

from turismo.service.lugares_service import LugaresService
from turismo.service.tradiciones_service import TradicionesService
from turismo.textos import clave_texto


# Pruebas unitarias aisladas: no usan base de datos ni API, el repositorio se simula con mocks.
def un_lugar(**cambios):
    datos = dict(pk=1, nombre='Casa de la Cultura', municipio='Municipio de ejemplo', activo=True)
    datos.update(cambios)
    return SimpleNamespace(**datos)


def una_tradicion(**cambios):
    datos = dict(pk=7, nombre='Fiesta del rio', municipio='Municipio de ejemplo', activo=True,
                 lugar=None, lugar_id=None)
    datos.update(cambios)
    return SimpleNamespace(**datos)


class ClaveTextoTests(SimpleTestCase):
    def test_ignora_mayusculas(self):
        self.assertEqual(clave_texto('MUSEO'), clave_texto('museo'))

    def test_une_espacios_repetidos_y_bordes(self):
        self.assertEqual(clave_texto('  Casa   de la  Cultura '), 'casa de la cultura')

    def test_conserva_la_diferencia_de_tilde(self):
        self.assertNotEqual(clave_texto('Salón'), clave_texto('Salon'))

    def test_mayusculas_con_tilde_coinciden(self):
        self.assertEqual(clave_texto('SALÓN'), clave_texto('salón'))


@patch('turismo.service.lugares_service.LugaresRepository')
class LugaresServiceUnitTests(SimpleTestCase):
    def test_crear_guarda_si_no_hay_repetido(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetido.return_value = False
        LugaresService().crear(nombre='Museo', municipio='San Jose')
        repo.crear.assert_called_once_with(nombre='Museo', municipio='San Jose')

    def test_crear_rechaza_repetido_y_no_guarda(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetido.return_value = True
        with self.assertRaises(ValueError):
            LugaresService().crear(nombre='Museo', municipio='San Jose')
        repo.crear.assert_not_called()

    def test_validar_repetido_excluye_el_propio_registro(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetido.return_value = False
        LugaresService().actualizar(un_lugar(pk=5), direccion='Calle 2')
        repo.buscar_repetido.assert_called_once_with('Casa de la Cultura', 'Municipio de ejemplo', 5)

    def test_actualizar_rechaza_lugar_inactivo(self, repo_clase):
        repo = repo_clase.return_value
        with self.assertRaises(ValueError):
            LugaresService().actualizar(un_lugar(activo=False), nombre='Otro')
        repo.actualizar.assert_not_called()

    def test_actualizar_rechaza_cambiar_municipio_con_tradiciones(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetido.return_value = False
        repo.tiene_tradiciones.return_value = True
        with self.assertRaises(ValueError):
            LugaresService().actualizar(un_lugar(), municipio='Otro municipio')
        repo.actualizar.assert_not_called()

    def test_actualizar_permite_cambiar_solo_mayusculas_del_municipio(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetido.return_value = False
        repo.tiene_tradiciones.return_value = True
        LugaresService().actualizar(un_lugar(), municipio='MUNICIPIO DE EJEMPLO')
        repo.actualizar.assert_called_once()

    def test_desactivar_delega_en_el_repositorio(self, repo_clase):
        lugar = un_lugar()
        LugaresService().desactivar(lugar)
        repo_clase.return_value.desactivar.assert_called_once_with(lugar)


@patch('turismo.service.tradiciones_service.TradicionesRepository')
class TradicionesServiceUnitTests(SimpleTestCase):
    def test_crear_sin_lugar_es_valido(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetida.return_value = False
        TradicionesService().crear(nombre='Fiesta', municipio='Municipio de ejemplo', lugar=None)
        repo.crear.assert_called_once()

    def test_crear_rechaza_tradicion_repetida(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetida.return_value = True
        with self.assertRaises(ValueError):
            TradicionesService().crear(nombre='Fiesta', municipio='Municipio de ejemplo')
        repo.crear.assert_not_called()

    def test_rechaza_asociar_lugar_inactivo_nuevo(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetida.return_value = False
        with self.assertRaises(ValueError):
            TradicionesService().crear(nombre='Fiesta', municipio='Municipio de ejemplo',
                                       lugar=un_lugar(activo=False))

    def test_rechaza_lugar_de_otro_municipio(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetida.return_value = False
        with self.assertRaises(ValueError):
            TradicionesService().crear(nombre='Fiesta', municipio='Municipio de ejemplo',
                                       lugar=un_lugar(municipio='Otro municipio'))

    def test_acepta_lugar_activo_del_mismo_municipio_aunque_cambien_mayusculas(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetida.return_value = False
        TradicionesService().crear(nombre='Fiesta', municipio='MUNICIPIO DE EJEMPLO', lugar=un_lugar())
        repo.crear.assert_called_once()

    def test_conserva_vinculo_con_lugar_que_ya_esta_inactivo(self, repo_clase):
        repo = repo_clase.return_value
        repo.buscar_repetida.return_value = False
        lugar = un_lugar(activo=False)
        tradicion = una_tradicion(lugar=lugar, lugar_id=lugar.pk)
        TradicionesService().actualizar(tradicion, descripcion='Nueva descripcion de la tradicion local.')
        repo.actualizar.assert_called_once()

    def test_actualizar_rechaza_tradicion_inactiva(self, repo_clase):
        repo = repo_clase.return_value
        with self.assertRaises(ValueError):
            TradicionesService().actualizar(una_tradicion(activo=False), nombre='Otro')
        repo.actualizar.assert_not_called()

    def test_desactivar_delega_en_el_repositorio(self, repo_clase):
        tradicion = una_tradicion()
        TradicionesService().desactivar(tradicion)
        repo_clase.return_value.desactivar.assert_called_once_with(tradicion)
