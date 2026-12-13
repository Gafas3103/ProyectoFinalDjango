from django.db.models import Q, Sum
from django.db.models.functions import Coalesce
from turismo.models import EventoCultural, cupos_ocupados_evento
from turismo.textos import clave_texto


# ** Capa de repositorio de eventos culturales: la unica que consulta y guarda en la base (ORM de Django)
class EventosRepository:
    # consultas
    def listar(self, incluir_inactivos=False):
        eventos = self.con_ocupados(EventoCultural.objects.select_related('lugar', 'tradicion')).order_by('fecha_hora', 'id')
        if not incluir_inactivos:
            eventos = eventos.filter(activo=True)
        return eventos

    def buscar(self, id):
        return self.con_ocupados(EventoCultural.objects.select_related('lugar', 'tradicion')).filter(pk=id).first()

    def buscar_repetido(self, nombre, lugar_id, fecha_hora, excluir_id=None):
        eventos = EventoCultural.objects.filter(lugar_id=lugar_id, fecha_hora=fecha_hora)
        if excluir_id is not None:
            eventos = eventos.exclude(pk=excluir_id)
        return any(clave_texto(evento.nombre) == clave_texto(nombre) for evento in eventos.only('nombre'))

    def con_ocupados(self, eventos):
        return eventos.annotate(ocupados=Coalesce(Sum('reserva__cantidad', filter=Q(reserva__activo=True)), 0))

    def cupos_ocupados(self, evento):
        return cupos_ocupados_evento(evento)

    def tiene_reservas(self, evento):
        return evento.reserva_set.filter(activo=True).exists()

    # guardar
    def crear(self, **data):
        return EventoCultural.objects.create(**data)

    def actualizar(self, evento, **data):
        for campo, valor in data.items():
            setattr(evento, campo, valor)
        evento.save()
        return evento

    # borrado logico: la fila se conserva
    def desactivar(self, evento):
        evento.activo = False
        evento.save(update_fields=['activo'])
