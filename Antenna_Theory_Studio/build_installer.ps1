<#
.SYNOPSIS
    Builds the Windows Installer (dist\AntennaTheoryStudio_Setup.exe) using
    PyInstaller (--onedir for instant ~1.5 s startup) + Inno Setup 6 (LZMA2).

.EXAMPLE
    .\build_installer.ps1
#>
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# 1. Locate PyInstaller
$pyi = Get-Command pyinstaller -ErrorAction SilentlyContinue
if (-not $pyi) {
    Write-Host "Installing PyInstaller..." -ForegroundColor Cyan
    python -m pip install pyinstaller
}

# 2. Locate Inno Setup 6 Compiler (ISCC.exe)
$isccCandidates = @(
    (Get-Command iscc -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue),
    (Join-Path $env:LOCALAPPDATA "Programs\Inno Setup 6\ISCC.exe"),
    "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
    "C:\Program Files\Inno Setup 6\ISCC.exe"
)
$iscc = $isccCandidates | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $iscc) {
    throw "Inno Setup 6 (ISCC.exe) not found. Install it once with: winget install JRSoftware.InnoSetup"
}

Write-Host "Step 1/2: Building fast --onedir bundle (dist\AntennaTheoryStudio)..." -ForegroundColor Cyan
pyinstaller --noconfirm --clean antenna_studio_installer.spec

Write-Host "Step 2/2: Compiling Windows Installer with Inno Setup 6..." -ForegroundColor Cyan
& $iscc "installer.iss"

$setupPath = Join-Path $PSScriptRoot "dist\AntennaTheoryStudio_Setup.exe"
if (Test-Path $setupPath) {
    $mb = [math]::Round((Get-Item $setupPath).Length / 1MB, 1)
    Write-Host "`nDONE! Built $setupPath ($mb MB)" -ForegroundColor Green
} else {
    throw "Inno Setup finished but dist\AntennaTheoryStudio_Setup.exe was not found."
}
