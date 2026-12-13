from django.db import transaction
from turismo.models import Reserva, EventoCultural, cupos_ocupados_evento


# ** Capa de repositorio de reservas: la unica que consulta y guarda en la base (ORM de Django)
class ReservasRepository:
    # consultas
    def listar(self, usuario, todas=False, incluir_canceladas=False):
        reservas = Reserva.objects.select_related('evento', 'usuario')
        if not todas:
            reservas = reservas.filter(usuario=usuario)
        if not incluir_canceladas:
            reservas = reservas.filter(activo=True)
        return reservas

    def buscar(self, id):
        return Reserva.objects.select_related('evento', 'usuario').filter(pk=id).first()

    def buscar_activa(self, usuario_id, evento_id):
        return Reserva.objects.filter(usuario_id=usuario_id, evento_id=evento_id, activo=True).first()

    def cupos_ocupados(self, evento):
        return cupos_ocupados_evento(evento)

    def tiene_confirmadas(self, evento):
        return Reserva.objects.filter(evento=evento, activo=True).exists()

    # ** Concurrencia: la fila del evento se bloquea hasta terminar la transaccion
    def transaccion(self):
        return transaction.atomic()

    def bloquear_evento(self, id):
        return EventoCultural.objects.select_for_update().select_related('lugar').get(pk=id)

    # guardar
    def crear(self, **data):
        return Reserva.objects.create(**data)

    def actualizar_cantidad(self, reserva, cantidad):
        reserva.cantidad = cantidad
        reserva.save(update_fields=['cantidad'])
        return reserva

    # borrado logico: la fila se conserva
    def cancelar(self, reserva):
        reserva.estado = 'cancelada'
        reserva.activo = False
        reserva.save(update_fields=['estado', 'activo'])
