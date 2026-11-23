from rest_framework import serializers
from turismo.models import LugarCultural


# clases
class LugarSerializer(serializers.ModelSerializer):
    class Meta:
        model = LugarCultural
        fields = ['id', 'nombre', 'municipio', 'direccion', 'descripcion', 'activo']
        read_only_fields = ['id', 'activo']
