from django.utils import timezone
from rest_framework import serializers
from turismo.models import EventoCultural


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
        return self.context.get('ocupados', {}).get(evento.pk, 0)

    def get_cupos_disponibles(self, evento):
        return max(evento.cupos_totales - self.get_cupos_ocupados(evento), 0)

    def get_realizado(self, evento):
        return evento.fecha_hora <= timezone.now()
