from rest_framework import serializers
from customers.models import Customer


# clases
class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            'customer_id', 'customer_document', 'customer_name',
            'customer_email', 'customer_cellphone', 'customer_status', 'type_document',
        ]
        read_only_fields = ['customer_id']
