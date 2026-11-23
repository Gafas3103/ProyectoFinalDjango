from customers.models import Customer


# clases
class CustomersRepository:
    # consultas
    def list_customers(self):
        return Customer.objects.select_related('type_document').order_by('customer_id')

    def get_by_id(self, id):
        return Customer.objects.filter(pk=id).first()

    def get_by_email(self, email):
        return Customer.objects.filter(customer_email__iexact=email).first()

    def get_by_document(self, document):
        return Customer.objects.filter(customer_document=document).first()

    # guardar
    def create(self, **data):
        return Customer.objects.create(**data)

    def update(self, customer, **data):
        for field, value in data.items():
            setattr(customer, field, value)
        customer.save()
        return customer

    def deactivate(self, customer):
        customer.customer_status = '0'
        customer.save(update_fields=['customer_status'])
