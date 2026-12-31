param(
    [string]$Python = "python",
    [string]$InnoCompiler = $null,
    [string]$BuildRoot = "$PSScriptRoot\..\build-installer"
)
$ErrorActionPreference = "Stop"
if (-not $InnoCompiler) {
    $locations = @("$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
                   "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe")
    $InnoCompiler = $locations | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $InnoCompiler -or -not (Test-Path $InnoCompiler)) {
    throw "Inno Setup 6 não encontrado. Informe -InnoCompiler."
}
$root = (Resolve-Path "$PSScriptRoot\..").Path
New-Item -ItemType Directory -Force $BuildRoot | Out-Null
$build = (Resolve-Path $BuildRoot).Path
$dist = Join-Path $build "dist"
$output = Join-Path $build "setup"
New-Item -ItemType Directory -Force $output | Out-Null
Push-Location $root
try {
    & $Python -m PyInstaller --noconfirm --clean --windowed --onedir --name GeoToolkit --distpath $dist --workpath "$build\pyi" --specpath $build app.py
    if ($LASTEXITCODE -ne 0) { throw "Falha no PyInstaller" }
    & $InnoCompiler "/DDistDir=$dist" "/DOutputDir=$output" "$PSScriptRoot\installer.iss"
    if ($LASTEXITCODE -ne 0) { throw "Falha no Inno Setup" }
} finally { Pop-Location }
