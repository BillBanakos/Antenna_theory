<#
.SYNOPSIS
    Builds the portable single-file Windows executable (dist\AntennaTheoryStudio.exe).
    Pass -Isolated to build inside a fresh .build_venv instead of the active Python.

.EXAMPLE
    .\build_exe.ps1
    .\build_exe.ps1 -Isolated
#>
param(
    [switch]$Isolated,
    [switch]$Clean
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ($Isolated) {
    $venvDir = Join-Path $PSScriptRoot ".build_venv"
    if ($Clean -and (Test-Path $venvDir)) {
        Remove-Item -Recurse -Force $venvDir
    }
    if (-not (Test-Path $venvDir)) {
        Write-Host "Creating isolated build environment (.build_venv)..." -ForegroundColor Cyan
        python -m venv $venvDir
    }
    $py = Join-Path $venvDir "Scripts\python.exe"
    $pyi = Join-Path $venvDir "Scripts\pyinstaller.exe"
    & $py -m pip install --upgrade pip
    & $py -m pip install -e . pyinstaller
    Write-Host "Building portable dist\AntennaTheoryStudio.exe (isolated)..." -ForegroundColor Green
    & $pyi --noconfirm --clean antenna_studio.spec
} else {
    $pyi = Get-Command pyinstaller -ErrorAction SilentlyContinue
    if (-not $pyi) {
        Write-Host "Installing PyInstaller..." -ForegroundColor Cyan
        python -m pip install pyinstaller
    }
    Write-Host "Building portable dist\AntennaTheoryStudio.exe..." -ForegroundColor Green
    pyinstaller --noconfirm --clean antenna_studio.spec
}

$exePath = Join-Path $PSScriptRoot "dist\AntennaTheoryStudio.exe"
if (Test-Path $exePath) {
    $mb = [math]::Round((Get-Item $exePath).Length / 1MB, 1)
    Write-Host "`nDONE! Built $exePath ($mb MB)" -ForegroundColor Green
} else {
    throw "Build finished but dist\AntennaTheoryStudio.exe was not found."
}
