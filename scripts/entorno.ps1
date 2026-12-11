# Prepara la terminal y respeta la conexion de .env
param([ValidateSet('postgres', 'e2e', 'sqlite')][string]$Base = 'postgres')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$activar = '.\.venv\Scripts\Activate.ps1'
if (!(Test-Path $activar)) { throw 'Primero crea .venv e instala requirements.txt.' }
. $activar

# Node local, si no hay una instalacion en PATH
$rutaNode = Join-Path $env:LOCALAPPDATA 'TurismoNode\ruta.txt'
if (!(Get-Command npm.cmd -ErrorAction SilentlyContinue) -and (Test-Path $rutaNode)) {
    $env:PATH = (Get-Content $rutaNode -Raw).Trim() + ';' + $env:PATH
}

$env:TURISMO_BASE = $Base
if ($Base -ne 'sqlite') {
    $env:DB_ENGINE = 'postgresql'
    $tieneClave = python -c "from dotenv import load_dotenv; import os; load_dotenv('.env', encoding='utf-8-sig'); print(bool(os.environ.get('DB_PASSWORD')))"
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo leer la configuracion de PostgreSQL.' }
    if ($tieneClave -ne 'True') {
        $clave = Read-Host 'Clave de PostgreSQL' -AsSecureString
        $env:DB_PASSWORD = [System.Net.NetworkCredential]::new('', $clave).Password
    }
}

$configuracion = python -c "import json; from config.settings import DATABASES; d=DATABASES['default']; print(json.dumps({k:str(d.get(k,'')) for k in ['ENGINE','NAME','HOST','PORT']}))"
if ($LASTEXITCODE -ne 0) { throw 'No se pudo leer la base seleccionada.' }
$conexion = $configuracion | ConvertFrom-Json
if ($Base -ne 'sqlite' -and $conexion.HOST -in @('localhost', '127.0.0.1') -and $conexion.PORT -eq '5433') {
    $pgLocal = Join-Path $env:LOCALAPPDATA 'TurismoPostgres\data'
    if (Test-Path $pgLocal) { & "$PSScriptRoot\iniciar_postgres.ps1" }
}
Write-Host ('Base: ' + $conexion.ENGINE + ' / ' + $conexion.NAME) -ForegroundColor Cyan
