from rest_framework import serializers
from customers.models import TypeDocument


# clases
class TypeDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TypeDocument
        fields = ['type_id', 'type_name']
        read_only_fields = ['type_id']
