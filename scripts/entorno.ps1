# Prepara la terminal: entra a la carpeta, activa .venv y elige la base de datos.
# No se ejecuta solo: lo usan iniciar.ps1 y pruebas.ps1.
param([string]$Base = 'postgres')

Set-Location (Split-Path -Parent $PSScriptRoot)

$activar = '.\.venv\Scripts\Activate.ps1'
if (Test-Path $activar) { . $activar } else { Write-Warning 'No existe .venv. Crealo con: python -m venv .venv' }

if ($Base -eq 'sqlite') {
    # sin variables, settings.py usa db.sqlite3
    Remove-Item Env:DB_ENGINE, Env:DB_NAME -ErrorAction SilentlyContinue
    Write-Host 'Base de datos: SQLite (db.sqlite3)' -ForegroundColor Yellow
} else {
    $env:DB_ENGINE = 'postgresql'
    $env:DB_NAME = if ($Base -eq 'e2e') { 'db_turismo_e2e' } else { 'db_turismo' }
    $env:DB_USER = 'postgres'
    $env:DB_HOST = 'localhost'
    $env:DB_PORT = '5432'
    # la clave se pide oculta y solo vive en esta terminal
    if (-not $env:DB_PASSWORD) {
        $clave = Read-Host 'Clave de PostgreSQL' -AsSecureString
        $env:DB_PASSWORD = [System.Net.NetworkCredential]::new('', $clave).Password
    }
    Write-Host ('Base de datos: PostgreSQL (' + $env:DB_NAME + ')') -ForegroundColor Green
}
