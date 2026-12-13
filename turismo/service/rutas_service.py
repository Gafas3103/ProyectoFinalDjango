from turismo.repository.rutas_repository import RutasRepository
from turismo.textos import clave_texto


# ** Capa de servicio de rutas culturales: aqui van las reglas de negocio
# la API le pide todo al service y el service usa el repository para llegar a la base
class RutasService:
    # constructor
    def __init__(self, repository=None):
        self.repository = repository or RutasRepository()

    # consultas
    def listar(self, incluir_inactivas=False):
        return self.repository.listar(incluir_inactivas)

    def buscar(self, id):
        return self.repository.buscar(id)

    # ** Reglas de negocio (si algo no se cumple se lanza ValueError y la API responde 400)
    def validar(self, data, ruta=None):
        nombre = data.get('nombre', ruta.nombre if ruta else '')
        municipio = data.get('municipio', ruta.municipio if ruta else '')
        id = ruta.pk if ruta else None
        if self.repository.buscar_repetida(nombre, municipio, id):
            raise ValueError('Ya existe esa ruta en el municipio, revisa tambien las inactivas.')
        actuales = self.repository.lugares_de(ruta) if ruta else []
        lugares = data.get('lugares', actuales)
        if not lugares:
            raise ValueError('La ruta necesita al menos un lugar.')
        ids = [lugar.pk for lugar in lugares]
        if len(ids) != len(set(ids)):
            raise ValueError('Un lugar no puede repetirse en la misma ruta.')
        previos = {lugar.pk for lugar in actuales}
        for lugar in lugares:
            # un lugar que ya estaba en la ruta se conserva aunque despues se desactive
            if not lugar.activo and lugar.pk not in previos:
                raise ValueError('Solo puedes asociar lugares activos: ' + lugar.nombre + '.')
            if clave_texto(lugar.municipio) != clave_texto(municipio):
                raise ValueError('Todos los lugares deben pertenecer al municipio de la ruta: ' + lugar.nombre + '.')

    # guardar
    def crear(self, **data):
        data.setdefault('lugares', [])
        self.validar(data)
        return self.repository.crear(**data)

    def actualizar(self, ruta, **data):
        if not ruta.activo:
            raise ValueError('La ruta esta inactiva y no se puede editar.')
        self.validar(data, ruta)
        return self.repository.actualizar(ruta, **data)

    def desactivar(self, ruta):
        self.repository.desactivar(ruta)
