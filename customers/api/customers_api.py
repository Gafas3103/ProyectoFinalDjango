from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from customers.serializers.serializers_customers import CustomerSerializer
from customers.service.customers_service import CustomersService


# clases
class CustomerApi(APIView):
    # listar
    def get(self, request):
        customers = CustomersService().list_customers()
        return Response(CustomerSerializer(customers, many=True).data)

    # crear
    def post(self, request):
        serializer = CustomerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            customer = CustomersService().create_customer(**serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(CustomerSerializer(customer).data, status=status.HTTP_201_CREATED)


class CustomerSearchApi(APIView):
    # buscar
    def get(self, request):
        params = request.query_params
        fields = list(params)
        if fields not in [['email'], ['document']]:
            return Response({'detail': 'Envia solo email o document'}, status=status.HTTP_400_BAD_REQUEST)
        field = fields[0]
        value = params.get(field, '').strip()
        if not value or len(params.getlist(field)) != 1:
            return Response({'detail': 'Envia un solo valor y no lo dejes vacio'}, status=status.HTTP_400_BAD_REQUEST)
        service = CustomersService()
        if field == 'email':
            customer = service.get_customer_by_email(value)
        else:
            customer = service.get_customer_by_document(value)
        if customer is None:
            return Response({'detail': 'Cliente no encontrado'}, status=status.HTTP_404_NOT_FOUND)
        return Response(CustomerSerializer(customer).data)


class CustomerDetailApi(APIView):
    # consultar
    def get(self, request, id):
        customer = CustomersService().get_customer(id)
        if customer is None:
            return Response({'detail': 'Cliente no encontrado'}, status=status.HTTP_404_NOT_FOUND)
        return Response(CustomerSerializer(customer).data)

    # actualizar
    def put(self, request, id):
        return self.update_customer(request, id, partial=False)

    def patch(self, request, id):
        return self.update_customer(request, id, partial=True)

    def update_customer(self, request, id, partial):
        service = CustomersService()
        customer = service.get_customer(id)
        if customer is None:
            return Response({'detail': 'Cliente no encontrado'}, status=status.HTTP_404_NOT_FOUND)
        serializer = CustomerSerializer(customer, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        try:
            customer = service.update_customer(customer, **serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(CustomerSerializer(customer).data)

    # desactivar
    def delete(self, request, id):
        service = CustomersService()
        customer = service.get_customer(id)
        if customer is None:
            return Response({'detail': 'Cliente no encontrado'}, status=status.HTTP_404_NOT_FOUND)
        service.deactivate_customer(customer)
        return Response(status=status.HTTP_204_NO_CONTENT)
