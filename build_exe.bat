@echo off
chcp 65001 >nul
echo ===============================
echo Building Wallpaper by Monitor
echo ===============================

set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

if exist "dist" rmdir /s /q dist
if exist "build" rmdir /s /q build

set /p APP_VERSION=<VERSION

echo.
echo Generando ejecutable...
echo.

"%SCRIPT_DIR%venv\Scripts\python.exe" -m PyInstaller "%SCRIPT_DIR%wallpaper_by_monitor.spec" --clean

if %errorlevel% neq 0 (
    echo ERROR: Build fallo
    pause
    exit /b 1
)

echo.
echo Generando instalador...

set "ISCC_PATH="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC_PATH=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not defined ISCC_PATH if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC_PATH=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not defined ISCC_PATH if exist "%USERPROFILE%\AppData\Local\Programs\Inno Setup 6\ISCC.exe" set "ISCC_PATH=%USERPROFILE%\AppData\Local\Programs\Inno Setup 6\ISCC.exe"
if not defined ISCC_PATH if exist "%USERPROFILE%\Desktop\Inno Setup 6\ISCC.exe" set "ISCC_PATH=%USERPROFILE%\Desktop\Inno Setup 6\ISCC.exe"

if not defined ISCC_PATH (
    echo ERROR: Inno Setup no encontrado
    echo.
    echo Busca ISCC.exe en:
    echo   - %%ProgramFiles%%\Inno Setup 6\
    echo   - %%USERPROFILE%%\AppData\Local\Programs\Inno Setup 6\
    echo.
    echo Descarga desde: https://jrsoftware.org/isdl.php
    pause
    exit /b 1
)

"%ISCC_PATH%" /DAppVersion=%APP_VERSION% installer.iss

if %errorlevel% neq 0 (
    echo ERROR: Fallo al generar instalador
    pause
    exit /b 1
)

echo.
echo ===============================
echo Proceso completado
echo ===============================
echo.
echo Instalador: output\WallpaperByMonitor_v%APP_VERSION%_Setup.exe
echo.

pause
