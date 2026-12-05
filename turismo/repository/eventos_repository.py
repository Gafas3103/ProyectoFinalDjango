from turismo.models import EventoCultural
from turismo.textos import clave_texto


# clases
class EventosRepository:
    # consultas
    def listar(self, incluir_inactivos=False):
        eventos = EventoCultural.objects.select_related('lugar', 'tradicion').order_by('fecha_hora', 'id')
        if not incluir_inactivos:
            eventos = eventos.filter(activo=True)
        return eventos

    def buscar(self, id):
        return EventoCultural.objects.select_related('lugar', 'tradicion').filter(pk=id).first()

    def buscar_repetido(self, nombre, lugar_id, fecha_hora, excluir_id=None):
        eventos = EventoCultural.objects.filter(lugar_id=lugar_id, fecha_hora=fecha_hora)
        if excluir_id is not None:
            eventos = eventos.exclude(pk=excluir_id)
        return any(clave_texto(evento.nombre) == clave_texto(nombre) for evento in eventos.only('nombre'))

    def cupos_ocupados(self, evento):
        # se completa cuando existan las reservas
        return 0

    # guardar
    def crear(self, **data):
        return EventoCultural.objects.create(**data)

    def actualizar(self, evento, **data):
        for campo, valor in data.items():
            setattr(evento, campo, valor)
        evento.save()
        return evento

    def desactivar(self, evento):
        evento.activo = False
        evento.save(update_fields=['activo'])
