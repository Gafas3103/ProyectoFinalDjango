# Cobertura y SonarQube

## Cobertura con PostgreSQL

Fecha: 11 de diciembre de 2026. Version local: PostgreSQL 17.12 y Coverage.py
7.18.0. Se ejecutaron 166 pruebas Django y todas pasaron.

| Medida Python | Resultado |
| --- | ---: |
| Lineas medidas | 1219 |
| Lineas sin cubrir | 34 |
| Ramas posibles | 224 |
| Ramas sin cubrir | 8 |
| Cobertura de lineas | 97.21 % |
| Cobertura de ramas | 96.43 % |

La cobertura mide que codigo recorrieron las pruebas; no demuestra por si sola
que todos los resultados sean correctos. El detalle queda en `coverage.xml`.
Los logs locales estan en `.revision/` y no se suben a Git.

Para repetir la medicion:

```powershell
python -m pip install -r requirements-dev.txt
.\scripts\cobertura.ps1 -Base postgres
```

## Analisis de SonarQube

Analisis local realizado el 11 de diciembre de 2026 con SonarQube Community
Build 26.12.0.136340 y SonarScanner CLI 8.0.1.6346. La configuracion esta en
`sonar-project.properties`; se importo el informe Cobertura de Python.

| Resultado | Valor |
| --- | ---: |
| Quality Gate | OK |
| Bugs abiertos | 0 |
| Vulnerabilidades abiertas | 0 |
| Code smells abiertos | 0 |
| Cobertura de ramas del backend | 96.4 % |
| Cobertura total del proyecto que presenta Sonar | 50.6 % |

La cobertura total de Sonar incluye codigo HTML, JavaScript y CSS, pero no se
genero un informe de cobertura automatica para el frontend. Por eso ese valor
es menor que el 97.21 % medido para Python. No deben presentarse como si fueran
la misma medida.

Durante la primera revision se encontraron seis avisos de metodos HTTP sin
restringir a GET, cuatro encabezados de dialogo sin texto inicial accesible y
un uso innecesario de `list(...)[0]`. Se corrigieron con `require_GET`, texto
inicial "Detalle" y una sola conversion de los parametros a lista. Luego se
ejecutaron otra vez las 166 pruebas y SonarQube; los hallazgos quedaron cerrados.

El analisis esta disponible en [SonarQube local](http://127.0.0.1:9000/dashboard?id=rutas-con-historia)
mientras el servidor siga encendido. En este equipo se descargaron versiones
portatiles a `.revision/`, que esta ignorada por Git. Los datos de acceso
locales se encuentran en `.revision/sonar-login.txt`; no se deben copiar al
repositorio.

Para ejecutar Sonar en otro computador, generar `coverage.xml`, iniciar un
servidor compatible y crear un token local. En PowerShell, definir la URL y el
token como variables de entorno sin guardar el token en archivos versionados;
despues ejecutar el scanner desde la raiz del proyecto. Las versiones,
exclusiones e informe se encuentran en `sonar-project.properties`.

El resultado corresponde a esta version del directorio de trabajo. Sonar
registro una advertencia de SCM para seis archivos modificados sin informacion
de blame, porque los cambios aun no estan en un commit. No se hizo commit ni
push.

## Archivos

- `.coveragerc`: limita la cobertura Python a las aplicaciones del proyecto.
- `requirements-dev.txt`: agrega Coverage.py a las dependencias de desarrollo.
- `scripts/cobertura.ps1`: ejecuta pruebas y genera `coverage.xml`.
- `sonar-project.properties`: indica codigo, pruebas, exclusiones y cobertura.
- `coverage.xml`: informe Cobertura que se regenera con el comando indicado.
