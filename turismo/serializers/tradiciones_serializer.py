from rest_framework import serializers
from turismo.models import Tradicion


# clases
class TradicionSerializer(serializers.ModelSerializer):
    lugar_nombre = serializers.CharField(source='lugar.nombre', read_only=True, allow_null=True)
    tipo_nombre = serializers.CharField(source='get_tipo_display', read_only=True)

    class Meta:
        model = Tradicion
        fields = ['id', 'nombre', 'municipio', 'tipo', 'tipo_nombre', 'epoca', 'descripcion', 'lugar', 'lugar_nombre', 'activo']
        read_only_fields = ['id', 'activo']
