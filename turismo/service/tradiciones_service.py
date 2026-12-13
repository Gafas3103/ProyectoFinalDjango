from turismo.repository.tradiciones_repository import TradicionesRepository
from turismo.textos import clave_texto


# ** Capa de servicio de tradiciones: aqui van las reglas de negocio
# la API le pide todo al service y el service usa el repository para llegar a la base
class TradicionesService:
    # constructor
    def __init__(self):
        self.repository = TradicionesRepository()

    # consultas
    def listar(self, incluir_inactivas=False):
        return self.repository.listar(incluir_inactivas)

    def buscar(self, id):
        return self.repository.buscar(id)

    # ** Reglas de negocio (si algo no se cumple se lanza ValueError y la API responde 400)
    def validar(self, data, tradicion=None):
        nombre = data.get('nombre', tradicion.nombre if tradicion else '')
        municipio = data.get('municipio', tradicion.municipio if tradicion else '')
        id = tradicion.pk if tradicion else None
        if self.repository.buscar_repetida(nombre, municipio, id):
            raise ValueError('Ya existe esa tradicion en el municipio, revisa tambien las inactivas.')
        lugar = data.get('lugar', tradicion.lugar if tradicion else None)
        if lugar:
            mismo_lugar = tradicion is not None and tradicion.lugar_id == lugar.pk
            if not lugar.activo and not mismo_lugar:
                raise ValueError('Solo puedes asociar un lugar activo.')
            if clave_texto(lugar.municipio) != clave_texto(municipio):
                raise ValueError('La tradicion y el lugar deben pertenecer al mismo municipio.')

    # guardar
    def crear(self, **data):
        self.validar(data)
        return self.repository.crear(**data)

    def actualizar(self, tradicion, **data):
        if not tradicion.activo:
            raise ValueError('La tradicion esta inactiva y no se puede editar.')
        self.validar(data, tradicion)
        municipio = data.get('municipio', tradicion.municipio)
        if clave_texto(municipio) != clave_texto(tradicion.municipio) and self.repository.tiene_eventos(tradicion):
            raise ValueError('No puedes cambiar el municipio de una tradicion relacionada con eventos.')
        return self.repository.actualizar(tradicion, **data)

    def desactivar(self, tradicion):
        self.repository.desactivar(tradicion)
