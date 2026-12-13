from turismo.repository.lugares_repository import LugaresRepository
from turismo.textos import clave_texto


# ** Capa de servicio de lugares culturales: aqui van las reglas de negocio
# la API le pide todo al service y el service usa el repository para llegar a la base
class LugaresService:
    # constructor
    def __init__(self):
        self.repository = LugaresRepository()

    # consultas
    def listar(self, incluir_inactivos=False):
        return self.repository.listar(incluir_inactivos)

    def buscar(self, id):
        return self.repository.buscar(id)

    # ** Reglas de negocio (si algo no se cumple se lanza ValueError y la API responde 400)
    def validar_repetido(self, data, lugar=None):
        nombre = data.get('nombre', lugar.nombre if lugar else '')
        municipio = data.get('municipio', lugar.municipio if lugar else '')
        id = lugar.pk if lugar else None
        if self.repository.buscar_repetido(nombre, municipio, id):
            raise ValueError('Ya existe ese lugar en el municipio, revisa tambien los inactivos.')

    # guardar
    def crear(self, **data):
        self.validar_repetido(data)
        return self.repository.crear(**data)

    def actualizar(self, lugar, **data):
        if not lugar.activo:
            raise ValueError('El lugar esta inactivo y no se puede editar.')
        self.validar_repetido(data, lugar)
        municipio = data.get('municipio', lugar.municipio)
        if clave_texto(municipio) != clave_texto(lugar.municipio):
            if self.repository.tiene_tradiciones(lugar):
                raise ValueError('No puedes cambiar el municipio de un lugar con tradiciones asociadas. Revisa sus vinculos primero.')
            if self.repository.tiene_rutas(lugar):
                raise ValueError('No puedes cambiar el municipio de un lugar que hace parte de rutas. Revisa sus rutas primero.')
            if self.repository.tiene_eventos(lugar):
                raise ValueError('No puedes cambiar el municipio de un lugar con eventos programados. Revisa sus eventos primero.')
        return self.repository.actualizar(lugar, **data)

    def desactivar(self, lugar):
        self.repository.desactivar(lugar)
