# Corre las pruebas: .\scripts\pruebas.ps1 [-Base postgres|e2e|sqlite]
param([ValidateSet('postgres', 'e2e', 'sqlite')][string]$Base = 'postgres')

. "$PSScriptRoot\entorno.ps1" -Base $Base
python manage.py check
if ($LASTEXITCODE -ne 0) { throw 'Fallo check.' }
python manage.py makemigrations --check --dry-run
if ($LASTEXITCODE -ne 0) { throw 'Hay cambios de modelos sin migracion.' }
python manage.py test
if ($LASTEXITCODE -ne 0) { throw 'Fallaron las pruebas de Django.' }
node --test tests/sesion.test.cjs
if ($LASTEXITCODE -ne 0) { throw 'Fallaron las pruebas de JavaScript.' }
