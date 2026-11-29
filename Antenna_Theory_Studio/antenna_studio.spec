# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec για standalone εκτελέσιμο του Antenna Theory Studio (PySide6).
Χτίσιμο:  pyinstaller antenna_studio.spec
Παράγει:  dist/AntennaTheoryStudio(.exe)

Οι σελίδες φορτώνονται lazy μέσω importlib, άρα δηλώνονται ρητά ως hiddenimports.
"""
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

a = Analysis(
    ['run.py'],
    pathex=[],
    binaries=[],
    datas=[('antenna_studio/examples', 'antenna_studio/examples')],
    hiddenimports=(collect_submodules('antenna_studio.modules')
                   + collect_submodules('antenna_studio.core')
                   + ['scipy.special', 'scipy.special._ufuncs', 'scipy.integrate', 'scipy.optimize',
                      'scipy.signal', 'matplotlib.backends.backend_qtagg',
                      'matplotlib.backends.backend_pdf']),
    hookspath=[],
    runtime_hooks=[],
    excludes=['tkinter', 'PyQt5', 'PyQt6'],
    cipher=block_cipher,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz, a.scripts, a.binaries, a.zipfiles, a.datas, [],
    name='AntennaTheoryStudio',
    debug=False, strip=False, upx=True, console=False,
)
