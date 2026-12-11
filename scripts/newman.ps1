# Corre la coleccion de Postman con Newman.
# Antes: aplicacion encendida, y las variables CYPRESS_USUARIO y CYPRESS_CLAVE en esta terminal.
param([string]$Url = 'http://127.0.0.1:8001')

Set-Location (Split-Path -Parent $PSScriptRoot)
$ErrorActionPreference = 'Stop'
$rutaNode = Join-Path $env:LOCALAPPDATA 'TurismoNode\ruta.txt'
if (!(Get-Command npx.cmd -ErrorAction SilentlyContinue) -and (Test-Path $rutaNode)) {
    $env:PATH = (Get-Content $rutaNode -Raw).Trim() + ';' + $env:PATH
}
if (!$env:CYPRESS_USUARIO -or !$env:CYPRESS_CLAVE) {
    throw 'Define CYPRESS_USUARIO y CYPRESS_CLAVE con el usuario de la base e2e.'
}
npx newman run postman/Turismo.newman.collection.json `
    --env-var "base_url=$Url" `
    --env-var "usuario=$env:CYPRESS_USUARIO" `
    --env-var "clave=$env:CYPRESS_CLAVE"
if ($LASTEXITCODE -ne 0) { throw 'Fallaron las pruebas de Newman.' }
