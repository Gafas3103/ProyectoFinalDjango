# Enciende la aplicacion: .\scripts\iniciar.ps1 [-Base postgres|e2e|sqlite] [-Puerto 8001]
param([ValidateSet('postgres', 'e2e', 'sqlite')][string]$Base = 'postgres', [int]$Puerto = 8001)

. "$PSScriptRoot\entorno.ps1" -Base $Base
python manage.py migrate
if ($LASTEXITCODE -ne 0) { throw 'No se pudo preparar la base; no se iniciara el servidor.' }
Write-Host "Abre http://127.0.0.1:$Puerto/  (Ctrl + C para apagar)" -ForegroundColor Cyan
python manage.py runserver $Puerto
