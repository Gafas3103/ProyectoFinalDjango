from django.shortcuts import render
from django.views.decorators.http import require_GET


# pantalla
@require_GET
def inicio(request):
    return render(request, 'turismo/inicio.html')


@require_GET
def tradiciones(request):
    return render(request, 'turismo/tradiciones.html')


@require_GET
def rutas(request):
    return render(request, 'turismo/rutas.html')


@require_GET
def eventos(request):
    return render(request, 'turismo/eventos.html')


@require_GET
def reservas(request):
    return render(request, 'turismo/reservas.html')


@require_GET
def resenas(request):
    return render(request, 'turismo/resenas.html')
