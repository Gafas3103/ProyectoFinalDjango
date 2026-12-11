$ErrorActionPreference = 'Stop'

# instalacion local de este equipo
$carpetaPg = Join-Path $env:LOCALAPPDATA 'TurismoPostgres'
$pgCtl = Join-Path $carpetaPg 'pgsql\bin\pg_ctl.exe'
$datosPg = Join-Path $carpetaPg 'data'
$logPg = Join-Path $carpetaPg 'postgres.log'

if (!(Test-Path -LiteralPath $pgCtl) -or !(Test-Path -LiteralPath $datosPg)) {
    throw 'No se encontro la instalacion local. Consulta docs/PRUEBA_POSTGRESQL.md.'
}

& $pgCtl -D $datosPg status
if ($LASTEXITCODE -eq 0) {
    Write-Host 'PostgreSQL ya esta iniciado.'
    exit 0
}

& $pgCtl -D $datosPg -l $logPg -o '-p 5433 -h 127.0.0.1' -w start
if ($LASTEXITCODE -ne 0) {
    throw 'PostgreSQL no pudo iniciar. Revisa el archivo postgres.log de la instalacion local.'
}
