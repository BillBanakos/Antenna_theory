# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec για standalone Windows/Linux/macOS εκτελέσιμο του
Antenna Theory Studio v4 (PySide6).

Χτίσιμο (προτείνεται μέσω .\build_exe.ps1 ή build_exe.bat για μικρό μέγεθος):
    pyinstaller --noconfirm antenna_studio.spec

Παράγει:
    dist/AntennaTheoryStudio.exe  (με εικονίδιο + splash screen)
"""
import os
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

ICON_PATH = os.path.join('antenna_studio', 'assets', 'app_icon.ico')
SPLASH_PATH = os.path.join('antenna_studio', 'assets', 'splash.png')

a = Analysis(
    ['run.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('antenna_studio/examples', 'antenna_studio/examples'),
        ('antenna_studio/assets', 'antenna_studio/assets'),
    ],
    hiddenimports=(
        collect_submodules('antenna_studio.modules')
        + collect_submodules('antenna_studio.core')
        + [
            'scipy.special',
            'scipy.special._ufuncs',
            'scipy.integrate',
            'scipy.optimize',
            'scipy.signal',
            'matplotlib.backends.backend_qtagg',
            'matplotlib.backends.backend_pdf',
        ]
    ),
    hookspath=[],
    runtime_hooks=[],
    excludes=[
        # Αποκλεισμός άσχετων βαριών βιβλιοθηκών για μικρό, γρήγορο .exe
        'tkinter', 'PyQt5', 'PyQt6', 'torch', 'torchaudio', 'torchvision',
        'pyaedt', 'pyedb', 'pandas', 'sympy', 'IPython', 'jupyter', 'notebook',
        'pytest', 'selenium', 'PIL.ImageQt',
        # Μη χρησιμοποιούμενα PySide6 sub-modules (~150 MB εξοικονόμηση!)
        'PySide6.QtWebEngine', 'PySide6.QtWebEngineCore', 'PySide6.QtWebEngineWidgets',
        'PySide6.QtQuick', 'PySide6.QtQml', 'PySide6.QtMultimedia', 'PySide6.Qt3DCore',
        'PySide6.QtBluetooth', 'PySide6.QtCharts', 'PySide6.QtDataVisualization',
        'PySide6.QtDesigner', 'PySide6.QtHelp', 'PySide6.QtLocation', 'PySide6.QtNfc',
        'PySide6.QtPositioning', 'PySide6.QtRemoteObjects', 'PySide6.QtSensors',
        'PySide6.QtSerialPort', 'PySide6.QtSql', 'PySide6.QtTest',
    ],
    cipher=block_cipher,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

splash = Splash(
    SPLASH_PATH,
    binaries=a.binaries,
    datas=a.datas,
    text_pos=None,
    minify_script=True,
    always_on_top=True,
) if os.path.exists(SPLASH_PATH) else None

exe_args = [pyz, a.scripts, a.binaries, a.zipfiles, a.datas]
if splash is not None:
    exe_args += [splash, splash.binaries]

exe = EXE(
    *exe_args,
    [],
    name='AntennaTheoryStudio',
    icon=ICON_PATH if os.path.exists(ICON_PATH) else None,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
)
