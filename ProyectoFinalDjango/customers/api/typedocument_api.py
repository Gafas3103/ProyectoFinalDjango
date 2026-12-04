from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from customers.serializers.serializers_typedocument import TypeDocumentSerializer
from customers.service.typedocument_service import TypeDocumentService


# clases
class TypeDocumentApi(APIView):
    # listar
    def get(self, request):
        documents = TypeDocumentService().list_documents()
        return Response(TypeDocumentSerializer(documents, many=True).data)

    # crear
    def post(self, request):
        serializer = TypeDocumentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        document = TypeDocumentService().create_document(**serializer.validated_data)
        return Response(TypeDocumentSerializer(document).data, status=status.HTTP_201_CREATED)


class TypeDocumentDetailApi(APIView):
    # consultar
    def get(self, request, id):
        document = TypeDocumentService().get_document(id)
        if document is None:
            return Response({'detail': 'Tipo de documento no encontrado'}, status=status.HTTP_404_NOT_FOUND)
        return Response(TypeDocumentSerializer(document).data)

    # actualizar
    def put(self, request, id):
        return self.update_document(request, id, partial=False)

    def patch(self, request, id):
        return self.update_document(request, id, partial=True)

    def update_document(self, request, id, partial):
        service = TypeDocumentService()
        document = service.get_document(id)
        if document is None:
            return Response({'detail': 'Tipo de documento no encontrado'}, status=status.HTTP_404_NOT_FOUND)
        serializer = TypeDocumentSerializer(document, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        document = service.update_document(document, **serializer.validated_data)
        return Response(TypeDocumentSerializer(document).data)

    # eliminar
    def delete(self, request, id):
        service = TypeDocumentService()
        document = service.get_document(id)
        if document is None:
            return Response({'detail': 'Tipo de documento no encontrado'}, status=status.HTTP_404_NOT_FOUND)
        try:
            service.delete_document(document)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)
