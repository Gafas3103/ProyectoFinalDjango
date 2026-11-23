from django.db import models


# clases
class TypeDocument(models.Model):
    type_id = models.AutoField(primary_key=True)
    type_name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.type_name


class Customer(models.Model):
    customer_id = models.AutoField(primary_key=True)
    customer_document = models.CharField(max_length=20, unique=True)
    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField(unique=True)
    customer_cellphone = models.CharField(max_length=15, blank=True, null=True)
    customer_status = models.CharField(max_length=1, default='1', choices=[('1', 'Activo'), ('0', 'Inactivo')])
    type_document = models.ForeignKey(TypeDocument, on_delete=models.PROTECT)

    def __str__(self):
        return self.customer_name
