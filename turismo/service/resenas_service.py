from django.utils import timezone
from turismo.repository.resenas_repository import ResenasRepository

SIN_RESERVA = 'No encontramos esa reserva entre las tuyas.'


# ** Capa de servicio de reseñas: aqui van las reglas de negocio
# la API le pide todo al service y el service usa el repository para llegar a la base
class ResenasService:
    # constructor
    def __init__(self, repository=None, ahora=None):
        self.repository = repository or ResenasRepository()
        self.ahora = ahora or timezone.now

    # permisos
    def es_autor_o_admin(self, resena, usuario):
        return bool(usuario.is_staff or resena.reserva.usuario_id == usuario.pk)

    # consultas
    def listar(self, usuario, evento_id=None, solo_mias=False, incluir_inactivas=False):
        return self.repository.listar(
            evento_id=evento_id,
            autor_id=usuario.pk if solo_mias else None,
            incluir_inactivas=incluir_inactivas,
            visibles_para=None if usuario.is_staff else usuario.pk)

    def buscar(self, id, usuario):
        resena = self.repository.buscar(id)
        # las reseñas eliminadas solo las ve su autor o un administrador
        if resena is None or (not resena.activo and not self.es_autor_o_admin(resena, usuario)):
            return None
        return resena

    # ** Reglas de negocio (si algo no se cumple se lanza ValueError y la API responde 400)
    def validar_reserva(self, reserva, usuario):
        # quien no es dueño de la reserva recibe el mismo mensaje que si no existiera
        if reserva is None or reserva.usuario_id != usuario.pk:
            raise ValueError(SIN_RESERVA)
        if not reserva.activo:
            raise ValueError('Solo puedes resenar un evento con una reserva confirmada.')
        if reserva.evento.fecha_hora > self.ahora():
            raise ValueError('El evento aun no se realiza: podras dejar tu resena despues.')

    # guardar
    def crear(self, usuario, reserva, calificacion, comentario):
        with self.repository.transaccion():
            bloqueada = self.repository.bloquear_reserva(reserva.pk)
            self.validar_reserva(bloqueada, usuario)
            if self.repository.buscar_activa_de_reserva(bloqueada.pk):
                raise ValueError('Ya dejaste una resena para este evento. Editala o eliminala.')
            return self.repository.crear(reserva=bloqueada, calificacion=calificacion, comentario=comentario)

    def actualizar(self, resena, calificacion, comentario):
        if not resena.activo:
            raise ValueError('La resena esta eliminada y no se puede editar.')
        return self.repository.actualizar(resena, calificacion, comentario)

    def eliminar(self, resena):
        # repetir la eliminacion no cambia nada
        if resena.activo:
            self.repository.desactivar(resena)
