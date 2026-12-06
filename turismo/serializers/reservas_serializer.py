from rest_framework import serializers
from turismo.models import Reserva, EventoCultural


# clases
class ReservaSerializer(serializers.ModelSerializer):
    evento = serializers.PrimaryKeyRelatedField(queryset=EventoCultural.objects.all())
    evento_nombre = serializers.CharField(source='evento.nombre', read_only=True)
    evento_fecha = serializers.DateTimeField(source='evento.fecha_hora', read_only=True)
    usuario_nombre = serializers.CharField(source='usuario.username', read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Reserva
        fields = ['id', 'evento', 'evento_nombre', 'evento_fecha', 'usuario', 'usuario_nombre',
                  'cantidad', 'total', 'estado', 'creada', 'activo']
        read_only_fields = ['id', 'usuario', 'estado', 'creada', 'activo']

    def get_total(self, reserva):
        return str(reserva.evento.precio * reserva.cantidad)
