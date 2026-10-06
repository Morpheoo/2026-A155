[CmdletBinding()]
param(
    # Instalador a distribuir. Por defecto, el que genera build_offline.ps1.
    [string]$Instalador = (Join-Path $PSScriptRoot "output\TT_Ratones_2026_Offline_CPU_Setup.exe")
)

# Arma la carpeta lista para copiar a una USB: el instalador, su huella
# SHA-256, las instrucciones y el verificador de copia. Solo se necesita el
# .exe para instalar; lo demas ayuda a quien lo recibe.

$ErrorActionPreference = "Stop"

$plantillas = Join-Path $PSScriptRoot "usb"
$destino = Join-Path $PSScriptRoot "output\USB\TT_Ratones_2026"
$nombreExe = "TT_Ratones_2026_Offline_CPU_Setup.exe"

if (-not (Test-Path -LiteralPath $Instalador -PathType Leaf)) {
    throw "No se encontro el instalador: $Instalador. Ejecuta primero build_offline.ps1."
}

if (Test-Path -LiteralPath $destino) {
    Remove-Item -LiteralPath $destino -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $destino | Out-Null

Write-Host "[1/3] Copiando instalador..."
Copy-Item -LiteralPath $Instalador -Destination (Join-Path $destino $nombreExe)

Write-Host "[2/3] Calculando huella SHA-256..."
$hash = (Get-FileHash -LiteralPath (Join-Path $destino $nombreExe) -Algorithm SHA256).Hash
# ASCII sin BOM: Verificar_copia.cmd lo lee con "set /p".
[IO.File]::WriteAllText((Join-Path $destino "SHA256.txt"), "$hash`r`n", [Text.Encoding]::ASCII)

Write-Host "[3/3] Copiando instrucciones y verificador..."
Copy-Item -LiteralPath (Join-Path $plantillas "LEEME.txt") -Destination $destino
Copy-Item -LiteralPath (Join-Path $plantillas "Verificar_copia.cmd") -Destination $destino

$tamano = (Get-ChildItem -LiteralPath $destino -File | Measure-Object Length -Sum).Sum
Write-Host ""
Write-Host "[OK] Carpeta lista: $destino"
Write-Host ("     Tamano total: {0:N2} GB  |  SHA-256: {1}" -f ($tamano / 1GB), $hash)
Write-Host "     Copia la carpeta TT_Ratones_2026 completa a la USB."
