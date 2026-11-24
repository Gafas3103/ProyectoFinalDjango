from django.shortcuts import render


# pantalla
def inicio(request):
    return render(request, 'turismo/inicio.html')


def tradiciones(request):
    return render(request, 'turismo/tradiciones.html')
