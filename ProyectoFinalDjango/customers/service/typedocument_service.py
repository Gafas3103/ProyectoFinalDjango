from django.db.models.deletion import ProtectedError
from customers.repository.typedocument_repository import TypeDocumentRepository


# clases
class TypeDocumentService:
    # constructor
    def __init__(self):
        self.repository = TypeDocumentRepository()

    # consultas
    def list_documents(self):
        return self.repository.list_documents()

    def get_document(self, id):
        return self.repository.get_by_id(id)

    # guardar
    def create_document(self, **data):
        return self.repository.create(**data)

    def update_document(self, document, **data):
        return self.repository.update(document, **data)

    def delete_document(self, document):
        try:
            self.repository.delete(document)
        except ProtectedError:
            raise ValueError('No se puede eliminar, hay clientes con este tipo de documento')
