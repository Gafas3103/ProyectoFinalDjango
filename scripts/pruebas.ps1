# Corre las pruebas: .\scripts\pruebas.ps1 [-Base postgres|e2e|sqlite]
param([string]$Base = 'postgres')

. "$PSScriptRoot\entorno.ps1" -Base $Base
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
node --test tests/sesion.test.cjs
