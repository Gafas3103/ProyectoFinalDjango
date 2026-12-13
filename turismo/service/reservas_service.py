from django.utils import timezone
from turismo.repository.reservas_repository import ReservasRepository


# ** Capa de servicio de reservas: aqui van las reglas de negocio
# la API le pide todo al service y el service usa el repository para llegar a la base
class ReservasService:
    # constructor
    def __init__(self, repository=None, ahora=None):
        self.repository = repository or ReservasRepository()
        self.ahora = ahora or timezone.now

    # consultas
    def listar(self, usuario, incluir_canceladas=False):
        return self.repository.listar(usuario, usuario.is_staff, incluir_canceladas)

    def buscar(self, id, usuario):
        reserva = self.repository.buscar(id)
        # quien no es dueno ni administrador no sabe que la reserva existe
        if reserva is None or not (usuario.is_staff or reserva.usuario_id == usuario.pk):
            return None
        return reserva

    # ** Reglas de negocio (si algo no se cumple se lanza ValueError y la API responde 400)
    def validar_evento(self, evento):
        if not evento.activo:
            raise ValueError('El evento esta inactivo y no recibe reservas.')
        if evento.fecha_hora <= self.ahora():
            raise ValueError('El evento ya se realizo y no recibe reservas.')

    def validar_cupos(self, evento, cantidad, propios=0):
        disponibles = evento.cupos_totales - (self.repository.cupos_ocupados(evento) - propios)
        if cantidad > disponibles:
            raise ValueError(f'No hay cupos suficientes: quedan {max(disponibles, 0)}.')

    # guardar
    def crear(self, usuario, evento, cantidad):
        # ** se bloquea el evento mientras se revisan los cupos: dos personas no pueden tomar el mismo cupo
        with self.repository.transaccion():
            evento = self.repository.bloquear_evento(evento.pk)
            self.validar_evento(evento)
            if self.repository.buscar_activa(usuario.pk, evento.pk):
                raise ValueError('Ya tienes una reserva confirmada para este evento. Cambia su cantidad o cancelala.')
            self.validar_cupos(evento, cantidad)
            return self.repository.crear(evento=evento, usuario=usuario, cantidad=cantidad)

    def actualizar(self, reserva, evento, cantidad):
        if evento.pk != reserva.evento_id:
            raise ValueError('No puedes cambiar el evento de una reserva. Cancela y crea otra.')
        if not reserva.activo:
            raise ValueError('La reserva esta cancelada y no se puede editar.')
        with self.repository.transaccion():
            evento = self.repository.bloquear_evento(reserva.evento_id)
            self.validar_evento(evento)
            self.validar_cupos(evento, cantidad, propios=reserva.cantidad)
            return self.repository.actualizar_cantidad(reserva, cantidad)

    def cancelar(self, reserva):
        # repetir la cancelacion no cambia nada: los cupos se calculan con las reservas confirmadas
        if not reserva.activo:
            return
        with self.repository.transaccion():
            evento = self.repository.bloquear_evento(reserva.evento_id)
            if evento.fecha_hora <= self.ahora():
                raise ValueError('El evento ya se realizo: la reserva queda como registro.')
            self.repository.cancelar(reserva)
