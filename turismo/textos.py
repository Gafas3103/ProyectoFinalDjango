# comparar nombres sin depender de la base de datos
def clave_texto(texto):
    return ' '.join(texto.split()).casefold()
