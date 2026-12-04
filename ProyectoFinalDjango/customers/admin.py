from django.contrib import admin
from customers.models import Customer, TypeDocument


# registros
@admin.register(TypeDocument)
class TypeDocumentAdmin(admin.ModelAdmin):
    list_display = ['type_id', 'type_name']
    search_fields = ['type_name']


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['customer_id', 'customer_name', 'customer_document', 'customer_status']
    search_fields = ['customer_name', 'customer_document', 'customer_email']
    list_filter = ['customer_status', 'type_document']
