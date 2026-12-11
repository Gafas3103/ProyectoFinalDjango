# Ejecuta k6 contra el servidor de pruebas del puerto 8002
param(
    [ValidateSet('humo', 'carga')][string]$Perfil = 'carga',
    [string]$Url = 'http://127.0.0.1:8002'
)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)

$comandoK6 = Get-Command k6 -ErrorAction SilentlyContinue
$ejecutableK6 = if ($comandoK6) { $comandoK6.Source } else {
    Join-Path $env:LOCALAPPDATA 'TurismoK6\k6-v2.4.0-windows-amd64\k6.exe'
}
if (!(Test-Path -LiteralPath $ejecutableK6)) {
    throw 'Instala k6: winget install k6 --source winget. Luego abre otra terminal.'
}

# en este equipo las credenciales e2e estan fuera de Git
if (!$env:CYPRESS_USUARIO -or !$env:CYPRESS_CLAVE) {
    $archivoCredenciales = '.revision\credenciales_e2e.json'
    if (Test-Path $archivoCredenciales) {
        $datos = Get-Content $archivoCredenciales -Raw | ConvertFrom-Json
        $env:CYPRESS_USUARIO = $datos.usuario
        $env:CYPRESS_CLAVE = $datos.clave
    } else {
        throw 'Define CYPRESS_USUARIO y CYPRESS_CLAVE con el usuario de pruebas.'
    }
}

New-Item -ItemType Directory -Path 'k6\resultados' -Force | Out-Null
$env:K6_URL = $Url
$env:K6_PERFIL = $Perfil
& $ejecutableK6 run k6/carga.js
if ($LASTEXITCODE -ne 0) { throw 'k6 fallo o no cumplio los limites. Revisa los resultados.' }
