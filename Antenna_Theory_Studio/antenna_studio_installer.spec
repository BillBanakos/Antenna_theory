# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller --onedir spec για τον Windows Installer (Inno Setup 6).

Χτίζει φάκελο dist/AntennaTheoryStudio/ ώστε η εφαρμογή να ανοίγει ακαριαία
(~1.5 s χωρίς αποσυμπίεση στο %TEMP% κάθε φορά) και συμπιέζεται σε
dist/AntennaTheoryStudio_Setup.exe με LZMA2 μέσω .\build_installer.ps1.
"""
import os
import sys
from PyInstaller.utils.hooks import collect_submodules

ROOT = os.path.abspath(SPECPATH)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

block_cipher = None

ICON_PATH = os.path.join(ROOT, 'antenna_studio', 'assets', 'app_icon.ico')
SPLASH_PATH = os.path.join(ROOT, 'antenna_studio', 'assets', 'splash.png')

mod_hidden = collect_submodules('antenna_studio.modules')
core_hidden = collect_submodules('antenna_studio.core')
assert len(mod_hidden) >= 40, f'Expected >=40 module hiddenimports, got {len(mod_hidden)}'
assert len(core_hidden) >= 15, f'Expected >=15 core hiddenimports, got {len(core_hidden)}'

a = Analysis(
    [os.path.join(ROOT, 'run.py')],
    pathex=[ROOT],
    binaries=[],
    datas=[
        (os.path.join(ROOT, 'antenna_studio', 'examples'), 'antenna_studio/examples'),
        (os.path.join(ROOT, 'antenna_studio', 'assets'), 'antenna_studio/assets'),
    ],
    hiddenimports=(
        mod_hidden
        + core_hidden
        + [
            'scipy.special',
            'scipy.special._ufuncs',
            'scipy.integrate',
            'scipy.optimize',
            'scipy.signal',
            'scipy.spatial',
            'scipy.linalg',
            'matplotlib.backends.backend_qtagg',
            'matplotlib.backends.backend_pdf',
        ]
    ),
    hookspath=[],
    runtime_hooks=[],
    excludes=[
        'tkinter', 'PyQt5', 'PyQt6', 'torch', 'torchaudio', 'torchvision',
        'tensorflow', 'pyaedt', 'pyedb', 'pandas', 'sympy', 'IPython',
        'jupyter', 'notebook', 'pytest', 'selenium', 'PIL.ImageQt',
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
) if os.path.exists(SPLASH_PATH) and sys.platform != 'darwin' else None  # not supported on macOS

exe_args = [pyz, a.scripts]
if splash is not None:
    exe_args += [splash]

exe = EXE(
    *exe_args,
    [],
    exclude_binaries=True,
    name='AntennaTheoryStudio',
    icon=ICON_PATH if os.path.exists(ICON_PATH) else None,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
)

collect_args = [exe, a.binaries, a.zipfiles, a.datas]
if splash is not None:
    collect_args += [splash.binaries]

coll = COLLECT(
    *collect_args,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='AntennaTheoryStudio',
)
