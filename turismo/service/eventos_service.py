from django.utils import timezone
from turismo.repository.eventos_repository import EventosRepository
from turismo.textos import clave_texto


# ** Capa de servicio de eventos culturales: aqui van las reglas de negocio
# la API le pide todo al service y el service usa el repository para llegar a la base
class EventosService:
    # constructor
    def __init__(self, repository=None, ahora=None):
        self.repository = repository or EventosRepository()
        self.ahora = ahora or timezone.now

    # consultas
    def listar(self, incluir_inactivos=False):
        return self.repository.listar(incluir_inactivos)

    def buscar(self, id):
        return self.repository.buscar(id)

    # ** Reglas de negocio (si algo no se cumple se lanza ValueError y la API responde 400)
    def validar(self, data, evento=None):
        nombre = data.get('nombre', evento.nombre if evento else '')
        lugar = data.get('lugar', evento.lugar if evento else None)
        tradicion = data.get('tradicion', evento.tradicion if evento else None)
        fecha_hora = data.get('fecha_hora', evento.fecha_hora if evento else None)
        # fecha futura solo cuando se programa o se cambia la fecha
        if evento is None or fecha_hora != evento.fecha_hora:
            if fecha_hora <= self.ahora():
                raise ValueError('La fecha y hora del evento deben ser futuras.')
        if self.repository.buscar_repetido(nombre, lugar.pk, fecha_hora, evento.pk if evento else None):
            raise ValueError('Ya existe ese evento en el mismo lugar y horario, revisa tambien los inactivos.')
        # un lugar nuevo debe estar activo; si el lugar no cambia se conserva el vinculo
        lugar_nuevo = evento is None or evento.lugar_id != lugar.pk
        if lugar_nuevo and not lugar.activo:
            raise ValueError('Solo puedes programar eventos en un lugar activo.')
        if tradicion:
            tradicion_nueva = evento is None or evento.tradicion_id != tradicion.pk
            if tradicion_nueva and not tradicion.activo:
                raise ValueError('Solo puedes relacionar una tradicion activa.')
            if clave_texto(tradicion.municipio) != clave_texto(lugar.municipio):
                raise ValueError('La tradicion y el lugar del evento deben pertenecer al mismo municipio.')
        if evento is not None and 'cupos_totales' in data:
            ocupados = self.repository.cupos_ocupados(evento)
            if data['cupos_totales'] < ocupados:
                raise ValueError(f'No puedes dejar menos cupos que las reservas confirmadas ({ocupados}).')

    # guardar
    def crear(self, **data):
        self.validar(data)
        return self.repository.crear(**data)

    def actualizar(self, evento, **data):
        if not evento.activo:
            raise ValueError('El evento esta inactivo y no se puede editar.')
        self.validar(data, evento)
        return self.repository.actualizar(evento, **data)

    def desactivar(self, evento):
        if self.repository.tiene_reservas(evento):
            raise ValueError('El evento tiene reservas confirmadas. Cancelalas antes de desactivarlo.')
        self.repository.desactivar(evento)
