from customers.repository.customers_repository import CustomersRepository


# clases
class CustomersService:
    # constructor
    def __init__(self):
        self.repository = CustomersRepository()

    # consultas
    def list_customers(self):
        return self.repository.list_customers()

    def get_customer(self, id):
        return self.repository.get_by_id(id)

    def get_customer_by_email(self, email):
        return self.repository.get_by_email(email)

    def get_customer_by_document(self, document):
        return self.repository.get_by_document(document)

    # validaciones
    def validate_unique(self, data, customer=None):
        email = data.get('customer_email')
        document = data.get('customer_document')
        if email:
            existing = self.repository.get_by_email(email)
            if existing and (customer is None or existing.pk != customer.pk):
                raise ValueError('Ya existe un cliente con ese correo')
        if document:
            existing = self.repository.get_by_document(document)
            if existing and (customer is None or existing.pk != customer.pk):
                raise ValueError('Ya existe un cliente con ese documento')

    # guardar
    def create_customer(self, **data):
        self.validate_unique(data)
        return self.repository.create(**data)

    def update_customer(self, customer, **data):
        if customer.customer_status != '1':
            raise ValueError('El cliente esta inactivo, no se puede actualizar')
        self.validate_unique(data, customer)
        return self.repository.update(customer, **data)

    def deactivate_customer(self, customer):
        self.repository.deactivate(customer)
