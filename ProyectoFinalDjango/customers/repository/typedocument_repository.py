from customers.models import TypeDocument


# clases
class TypeDocumentRepository:
    # consultas
    def list_documents(self):
        return TypeDocument.objects.order_by('type_id')

    def get_by_id(self, id):
        return TypeDocument.objects.filter(pk=id).first()

    # guardar
    def create(self, **data):
        return TypeDocument.objects.create(**data)

    def update(self, document, **data):
        for field, value in data.items():
            setattr(document, field, value)
        document.save()
        return document

    def delete(self, document):
        document.delete()
