<#
.SYNOPSIS
    Builds a clean, lean standalone Windows executable (dist\AntennaTheoryStudio.exe)
    using an isolated build virtual environment so global packages (torch, pyaedt, etc.)
    never bloat the .exe.

.EXAMPLE
    .\build_exe.ps1
    .\build_exe.ps1 -Clean
#>
param(
    [switch]$Clean
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$venvDir = Join-Path $PSScriptRoot ".build_venv"
if ($Clean -and (Test-Path $venvDir)) {
    Write-Host "Removing previous .build_venv..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force $venvDir
}

if (-not (Test-Path $venvDir)) {
    Write-Host "Creating clean isolated build environment (.build_venv)..." -ForegroundColor Cyan
    python -m venv $venvDir
}

$py = Join-Path $venvDir "Scripts\python.exe"
$pyi = Join-Path $venvDir "Scripts\pyinstaller.exe"

Write-Host "Installing minimal runtime + PyInstaller..." -ForegroundColor Cyan
& $py -m pip install --upgrade pip
& $py -m pip install -e . pyinstaller

Write-Host "Building dist\AntennaTheoryStudio.exe..." -ForegroundColor Green
& $pyi --noconfirm --clean antenna_studio.spec

$exePath = Join-Path $PSScriptRoot "dist\AntennaTheoryStudio.exe"
if (Test-Path $exePath) {
    $mb = [math]::Round((Get-Item $exePath).Length / 1MB, 1)
    Write-Host "`nSUCCESS: Built $exePath ($mb MB)" -ForegroundColor Green
} else {
    throw "Build finished but dist\AntennaTheoryStudio.exe was not found."
}
