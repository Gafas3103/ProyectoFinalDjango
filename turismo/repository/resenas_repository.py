from django.db import transaction
from django.db.models import Q
from turismo.models import Resena, Reserva


# ** Capa de repositorio de reseñas: la unica que consulta y guarda en la base (ORM de Django)
class ResenasRepository:
    # consultas
    def listar(self, evento_id=None, autor_id=None, incluir_inactivas=False, visibles_para=None):
        resenas = Resena.objects.select_related('reserva__evento', 'reserva__usuario')
        if evento_id is not None:
            resenas = resenas.filter(reserva__evento_id=evento_id)
        if autor_id is not None:
            resenas = resenas.filter(reserva__usuario_id=autor_id)
        if not incluir_inactivas:
            return resenas.filter(activo=True)
        # quien no es administrador solo ve sus propias reseñas eliminadas
        if visibles_para is not None:
            resenas = resenas.filter(Q(activo=True) | Q(reserva__usuario_id=visibles_para))
        return resenas

    def buscar(self, id):
        return Resena.objects.select_related('reserva__evento', 'reserva__usuario').filter(pk=id).first()

    def buscar_activa_de_reserva(self, reserva_id):
        return Resena.objects.filter(reserva_id=reserva_id, activo=True).first()

    def buscar_reserva(self, id):
        return Reserva.objects.select_related('evento', 'usuario').filter(pk=id).first()

    # ** Concurrencia: la fila de la reserva se bloquea hasta terminar la transaccion
    def transaccion(self):
        return transaction.atomic()

    def bloquear_reserva(self, id):
        return Reserva.objects.select_for_update().select_related('evento', 'usuario').get(pk=id)

    # guardar
    def crear(self, **data):
        return Resena.objects.create(**data)

    def actualizar(self, resena, calificacion, comentario):
        resena.calificacion = calificacion
        resena.comentario = comentario
        resena.save(update_fields=['calificacion', 'comentario'])
        return resena

    # borrado logico: la fila se conserva
    def desactivar(self, resena):
        resena.activo = False
        resena.save(update_fields=['activo'])
