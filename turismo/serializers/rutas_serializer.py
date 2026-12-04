from rest_framework import serializers
from turismo.models import RutaCultural, LugarCultural


# clases
class RutaSerializer(serializers.ModelSerializer):
    # lugares llega como lista de ids; el orden de la lista es el orden de las paradas
    lugares = serializers.PrimaryKeyRelatedField(many=True, queryset=LugarCultural.objects.all(), allow_empty=False, write_only=True)
    paradas = serializers.SerializerMethodField()

    class Meta:
        model = RutaCultural
        fields = ['id', 'nombre', 'municipio', 'descripcion', 'duracion_minutos', 'lugares', 'paradas', 'activo']
        read_only_fields = ['id', 'activo']

    def get_paradas(self, ruta):
        return [
            {'orden': parada.orden, 'lugar': parada.lugar_id, 'lugar_nombre': parada.lugar.nombre, 'lugar_activo': parada.lugar.activo}
            for parada in ruta.paradas.all()
        ]

    def to_representation(self, ruta):
        datos = super().to_representation(ruta)
        datos['lugares'] = [parada['lugar'] for parada in datos['paradas']]
        return datos
