from django.utils import timezone
from rest_framework import serializers
from turismo.models import EventoCultural, cupos_ocupados_evento


# clases
class EventoSerializer(serializers.ModelSerializer):
    lugar_nombre = serializers.CharField(source='lugar.nombre', read_only=True)
    tradicion_nombre = serializers.CharField(source='tradicion.nombre', read_only=True, allow_null=True)
    cupos_ocupados = serializers.SerializerMethodField()
    cupos_disponibles = serializers.SerializerMethodField()
    realizado = serializers.SerializerMethodField()

    class Meta:
        model = EventoCultural
        fields = ['id', 'nombre', 'descripcion', 'lugar', 'lugar_nombre', 'tradicion', 'tradicion_nombre',
                  'fecha_hora', 'cupos_totales', 'cupos_ocupados', 'cupos_disponibles', 'realizado', 'precio', 'activo']
        read_only_fields = ['id', 'activo']

    def get_cupos_ocupados(self, evento):
        # las consultas del repositorio ya traen el total; si no, se calcula
        ocupados = getattr(evento, 'ocupados', None)
        return cupos_ocupados_evento(evento) if ocupados is None else ocupados

    def get_cupos_disponibles(self, evento):
        return max(evento.cupos_totales - self.get_cupos_ocupados(evento), 0)

    def get_realizado(self, evento):
        return evento.fecha_hora <= timezone.now()
