from django.contrib import admin
from turismo.models import LugarCultural


@admin.register(LugarCultural)
class LugarAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'municipio', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre', 'municipio']
