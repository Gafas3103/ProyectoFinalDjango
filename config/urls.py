from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from customers.api.customers_api import CustomerApi, CustomerDetailApi, CustomerSearchApi
from customers.api.typedocument_api import TypeDocumentApi, TypeDocumentDetailApi


# rutas
urlpatterns = [
    path('admin/', admin.site.urls),
    path('customers/', CustomerApi.as_view(), name='customers'),
    path('customers/search/', CustomerSearchApi.as_view(), name='customer-search'),
    path('customers/<int:id>/', CustomerDetailApi.as_view(), name='customer-detail'),
    path('typedocuments/', TypeDocumentApi.as_view(), name='typedocuments'),
    path('typedocuments/<int:id>/', TypeDocumentDetailApi.as_view(), name='typedocument-detail'),
    path('api/token/', TokenObtainPairView.as_view(), name='token-obtain'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
]
