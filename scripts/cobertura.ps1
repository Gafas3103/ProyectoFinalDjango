# Genera cobertura Python para revisar con SonarQube
param([ValidateSet('postgres', 'e2e')][string]$Base = 'postgres')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
. "$PSScriptRoot\entorno.ps1" -Base $Base

python -m coverage --version
if ($LASTEXITCODE -ne 0) { throw 'Instala coverage: python -m pip install -r requirements-dev.txt' }
python -m coverage erase
if ($LASTEXITCODE -ne 0) { throw 'No se pudo limpiar la cobertura anterior.' }
python -m coverage run manage.py test
if ($LASTEXITCODE -ne 0) { throw 'Fallaron las pruebas de Django; no se genera cobertura.' }
python -m coverage report -m
if ($LASTEXITCODE -ne 0) { throw 'No se pudo mostrar la cobertura.' }
python -m coverage xml -o coverage.xml
if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear coverage.xml.' }
Write-Host 'Informe XML guardado en coverage.xml.' -ForegroundColor Green
