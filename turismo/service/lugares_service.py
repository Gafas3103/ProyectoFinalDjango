from turismo.repository.lugares_repository import LugaresRepository


# clases
class LugaresService:
    # constructor
    def __init__(self):
        self.repository = LugaresRepository()

    # consultas
    def listar(self, incluir_inactivos=False):
        return self.repository.listar(incluir_inactivos)

    def buscar(self, id):
        return self.repository.buscar(id)

    # validaciones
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
        return self.repository.actualizar(lugar, **data)

    def desactivar(self, lugar):
        self.repository.desactivar(lugar)
