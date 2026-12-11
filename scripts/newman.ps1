# Corre la coleccion de Postman con Newman.
# Antes: aplicacion encendida, y las variables CYPRESS_USUARIO y CYPRESS_CLAVE en esta terminal.
param([string]$Url = 'http://127.0.0.1:8001')

Set-Location (Split-Path -Parent $PSScriptRoot)
npx newman run postman/Turismo.newman.collection.json `
    --env-var "base_url=$Url" `
    --env-var "usuario=$env:CYPRESS_USUARIO" `
    --env-var "clave=$env:CYPRESS_CLAVE"
