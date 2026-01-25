# -*- mode: python ; coding: utf-8 -*-
# PyInstaller configuration file for Wallpaper by Monitor

block_cipher = None

# Read version from VERSION file
with open('VERSION', 'r') as f:
    version = f.read().strip()

a = Analysis(
    ['wallpaper_by_monitor/main.py'],
    pathex=['D:/DEV/tradersync/libreries/wallpaper_by_monitor'],
    binaries=[],
    datas=[
        ('wallpaper_by_monitor/images', 'images'),
        ('wallpaper_by_monitor/wallpapers', 'wallpapers'),
        ('VERSION', '.'),
    ],
    hiddenimports=[
        'ctypes',
        'winreg',
        'asyncio',
        'threading',
        'tkinter',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'customtkinter',
        'PIL',
        'PIL.Image',
        'PIL.ImageOps',
        'PIL.ImageDraw',
        'pywinstyles',
        'pystray',
        'win11toast',
        'tkinterdnd2',
        'darkdetect',
        'win32api',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'test',
        'tests',
        'pytest',
        '_pytest',
        'venv',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Wallpaper by Monitor',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='wallpaper_by_monitor/images/logo.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Wallpaper by Monitor',
)
