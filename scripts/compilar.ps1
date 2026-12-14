# Compila el ejecutable y arma el .zip de la versión, con su huella SHA-256.
# Lo usan GitHub Actions (.github/workflows/compilar.yml) y quien quiera compilarlo en su equipo.
#
# Uso:  powershell -ExecutionPolicy Bypass -File scripts\compilar.ps1 -Version 1.0 [-Python ruta\python.exe]
# Resultado: dist\ffps-subtitulos-es-v<Version>.zip y dist\ffps-subtitulos-es-v<Version>.zip.sha256

param(
    [Parameter(Mandatory = $true)][string]$Version,
    [string]$Python = "python"
)
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $PSScriptRoot
$salida = Join-Path $raiz "dist"
$trabajo = Join-Path $raiz "build"
$nombre = "Subtitulos FFPS"

foreach ($f in "programa\indice.npz", "programa\interfaz\interfaz-imagenes.npz", "transcripcion\final-es.json", "LICENSE", "empaquetado\LEEME.txt", "empaquetado\carga.json", "empaquetado\carga-fondo.png", "empaquetado\carga-baile.png") {
    if (-not (Test-Path (Join-Path $raiz $f))) { throw "Falta $f" }
}
Remove-Item $salida, $trabajo -Recurse -Force -ErrorAction SilentlyContinue
$archivoVersion = Join-Path (New-Item -ItemType Directory -Force (Join-Path ([IO.Path]::GetTempPath()) "ffps-version")) "version.txt"
Set-Content -Path $archivoVersion -Value $Version -Encoding ascii -NoNewline

& $Python -m PyInstaller --noconfirm --clean --onedir --windowed --name $nombre `
    --paths (Join-Path $raiz "programa") `
    --paths (Join-Path $raiz "programa\interfaz") `
    --add-data "$(Join-Path $raiz 'programa\interfaz\interfaz-imagenes.npz');." `
    --add-data "$(Join-Path $raiz 'programa\indice.npz');." `
    --add-data "$($archivoVersion);." `
    --add-data "$(Join-Path $raiz 'transcripcion\final-es.json');." `
    --add-data "$(Join-Path $raiz 'empaquetado\carga.json');." `
    --add-data "$(Join-Path $raiz 'empaquetado\carga-fondo.png');." `
    --add-data "$(Join-Path $raiz 'empaquetado\carga-baile.png');." `
    --distpath $salida --workpath $trabajo --specpath $trabajo `
    (Join-Path $raiz "programa\subtitulos.py")
if ($LASTEXITCODE -ne 0) { throw "PyInstaller falló" }

$carpeta = Join-Path $salida $nombre
Copy-Item (Join-Path $raiz "LICENSE") (Join-Path $carpeta "LICENSE.txt")
Copy-Item (Join-Path $raiz "empaquetado\LEEME.txt") (Join-Path $carpeta "LEEME.txt")

$zip = Join-Path $salida "ffps-subtitulos-es-v$Version.zip"
Compress-Archive -Path $carpeta -DestinationPath $zip -CompressionLevel Optimal
$huella = (Get-FileHash $zip -Algorithm SHA256).Hash
Set-Content -Path "$zip.sha256" -Value "$huella  $(Split-Path -Leaf $zip)" -Encoding ascii
Write-Host "Listo: $zip"
Write-Host "SHA-256: $huella"
