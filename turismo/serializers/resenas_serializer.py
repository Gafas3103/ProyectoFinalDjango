from rest_framework import serializers
from turismo.models import Resena, Reserva
from turismo.service.resenas_service import SIN_RESERVA


# clases
class ResenaSerializer(serializers.ModelSerializer):
    reserva = serializers.PrimaryKeyRelatedField(
        queryset=Reserva.objects.all(),
        error_messages={'does_not_exist': SIN_RESERVA, 'incorrect_type': SIN_RESERVA})
    evento = serializers.IntegerField(source='reserva.evento_id', read_only=True)
    evento_nombre = serializers.CharField(source='reserva.evento.nombre', read_only=True)
    usuario = serializers.IntegerField(source='reserva.usuario_id', read_only=True)
    usuario_nombre = serializers.CharField(source='reserva.usuario.username', read_only=True)
    puede_editar = serializers.SerializerMethodField()

    class Meta:
        model = Resena
        fields = ['id', 'reserva', 'evento', 'evento_nombre', 'usuario', 'usuario_nombre',
                  'calificacion', 'comentario', 'creada', 'activo', 'puede_editar']
        read_only_fields = ['id', 'creada', 'activo']

    # la pantalla solo ofrece editar y eliminar al autor o al administrador
    def get_puede_editar(self, resena):
        request = self.context.get('request')
        if request is None:
            return False
        usuario = request.user
        return bool(usuario.is_staff or resena.reserva.usuario_id == usuario.pk)

    def validate_comentario(self, valor):
        valor = valor.strip()
        if len(valor) < 10:
            raise serializers.ValidationError('El comentario debe tener al menos 10 caracteres.')
        return valor
