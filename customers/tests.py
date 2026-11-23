from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from customers.models import Customer, TypeDocument


# pruebas
class ApiTests(APITestCase):
    def setUp(self):
        get_user_model().objects.create_user(username='prueba', password='ClavePrueba2026!')
        response = self.client.post('/api/token/', {
            'username': 'prueba', 'password': 'ClavePrueba2026!'
        })
        self.assertEqual(response.status_code, 200)
        self.token = response.data['access']
        self.refresh = response.data['refresh']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token)
        self.document = TypeDocument.objects.create(type_name='Cedula')
        self.data = {
            'customer_document': '10001',
            'customer_name': 'Ana Perez',
            'customer_email': 'ana@example.com',
            'customer_cellphone': '3001234567',
            'type_document': self.document.pk,
        }

    def test_pide_token(self):
        self.client.credentials()
        for route in ['/customers/', '/typedocuments/']:
            self.assertEqual(self.client.get(route).status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer token-invalido')
        self.assertEqual(self.client.get('/customers/').status_code, 401)

    def test_renovar_token(self):
        self.client.credentials()
        response = self.client.post('/api/token/refresh/', {'refresh': self.refresh})
        self.assertEqual(response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + response.data['access'])
        self.assertEqual(self.client.get('/customers/').status_code, 200)

    def test_cliente_completo(self):
        response = self.client.post('/customers/', self.data, format='json')
        self.assertEqual(response.status_code, 201)
        route = '/customers/' + str(response.data['customer_id']) + '/'
        self.assertEqual(self.client.get(route).data['customer_name'], 'Ana Perez')
        self.assertEqual(len(self.client.get('/customers/').data), 1)
        updated = dict(self.data, customer_name='Ana Lopez')
        self.assertEqual(self.client.put(route, updated, format='json').status_code, 200)
        self.assertEqual(self.client.patch(route, {'customer_name': 'Ana Gomez'}).status_code, 200)
        self.assertEqual(self.client.delete(route).status_code, 204)
        customer = Customer.objects.get(pk=response.data['customer_id'])
        self.assertEqual(customer.customer_status, '0')
        self.assertEqual(self.client.patch(route, {'customer_name': 'Otra'}).status_code, 400)

    def test_duplicados_y_actualizacion_sin_cambiar_correo(self):
        first = self.client.post('/customers/', self.data, format='json')
        route = '/customers/' + str(first.data['customer_id']) + '/'
        self.assertEqual(self.client.put(route, self.data, format='json').status_code, 200)
        self.assertEqual(self.client.post('/customers/', self.data, format='json').status_code, 400)
        other = dict(self.data, customer_document='20002', customer_email='otra@example.com')
        second = self.client.post('/customers/', other, format='json')
        second_route = '/customers/' + str(second.data['customer_id']) + '/'
        self.assertEqual(self.client.patch(second_route, {'customer_email': self.data['customer_email']}).status_code, 400)

    def test_datos_invalidos(self):
        for changes in [
            {'customer_email': 'correo-malo'},
            {'type_document': 999999},
            {'customer_status': '9'},
            {'customer_name': ''},
        ]:
            response = self.client.post('/customers/', dict(self.data, **changes), format='json')
            self.assertEqual(response.status_code, 400)
        self.assertEqual(Customer.objects.count(), 0)

    def test_tipos_documento(self):
        response = self.client.post('/typedocuments/', {'type_name': 'Pasaporte'})
        self.assertEqual(response.status_code, 201)
        route = '/typedocuments/' + str(response.data['type_id']) + '/'
        self.assertEqual(self.client.get(route).data['type_name'], 'Pasaporte')
        self.assertEqual(self.client.put(route, {'type_name': 'Tarjeta'}).status_code, 200)
        self.assertEqual(self.client.patch(route, {'type_name': 'Cedula'}).status_code, 400)
        self.assertEqual(self.client.delete(route).status_code, 204)
        self.assertEqual(self.client.get(route).status_code, 404)

    def test_tipo_usado_no_se_borra(self):
        self.client.post('/customers/', self.data, format='json')
        route = '/typedocuments/' + str(self.document.pk) + '/'
        self.assertEqual(self.client.delete(route).status_code, 400)
        self.assertTrue(TypeDocument.objects.filter(pk=self.document.pk).exists())

    def test_registro_no_existe(self):
        for route in ['/customers/99999/', '/typedocuments/99999/']:
            self.assertEqual(self.client.get(route).status_code, 404)
            self.assertEqual(self.client.put(route, {}, format='json').status_code, 404)
            self.assertEqual(self.client.patch(route, {}, format='json').status_code, 404)
            self.assertEqual(self.client.delete(route).status_code, 404)

    def test_busquedas_cliente(self):
        response = self.client.post('/customers/', self.data, format='json')
        id = response.data['customer_id']
        for query in [
            {'email': 'ana@example.com'},
            {'email': 'ANA@EXAMPLE.COM'},
            {'document': '10001'},
        ]:
            result = self.client.get('/customers/search/', query)
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.data['customer_id'], id)
        for query in [{'email': 'no@example.com'}, {'document': '999999'}]:
            self.assertEqual(self.client.get('/customers/search/', query).status_code, 404)
        self.client.credentials()
        self.assertEqual(self.client.get('/customers/search/', {'document': '10001'}).status_code, 401)

    def test_busqueda_pide_un_solo_dato(self):
        for query in [
            {}, {'email': ''}, {'document': ' '},
            {'email': 'ana@example.com', 'document': '10001'}, {'nombre': 'Ana'},
        ]:
            self.assertEqual(self.client.get('/customers/search/', query).status_code, 400)
        self.assertEqual(self.client.get('/customers/search/?email=a&email=b').status_code, 400)
