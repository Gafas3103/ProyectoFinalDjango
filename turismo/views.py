from django.shortcuts import render


# pantalla
def inicio(request):
    return render(request, 'turismo/inicio.html')


def tradiciones(request):
    return render(request, 'turismo/tradiciones.html')


def rutas(request):
    return render(request, 'turismo/rutas.html')


def eventos(request):
    return render(request, 'turismo/eventos.html')


def reservas(request):
    return render(request, 'turismo/reservas.html')


def resenas(request):
    return render(request, 'turismo/resenas.html')
