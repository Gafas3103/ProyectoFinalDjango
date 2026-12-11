# Enciende la aplicacion: .\scripts\iniciar.ps1 [-Base postgres|e2e|sqlite] [-Puerto 8001]
param([string]$Base = 'postgres', [int]$Puerto = 8001)

. "$PSScriptRoot\entorno.ps1" -Base $Base
python manage.py migrate
Write-Host "Abre http://127.0.0.1:$Puerto/  (Ctrl + C para apagar)" -ForegroundColor Cyan
python manage.py runserver $Puerto
