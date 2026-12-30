@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0\.."

where python >nul 2>nul
if errorlevel 1 (
    echo [HATA] Python bulunamadi.
    exit /b 1
)

python -m PyInstaller --version >nul 2>nul
if errorlevel 1 (
    echo [HATA] PyInstaller kurulu degil. Kurmak icin: pip install pyinstaller
    exit /b 1
)

set "ICON_ARG="
if exist "assets\icon.ico" (
    set "ICON_ARG=--icon assets\icon.ico"
)

set "DATA_ARG="
if exist "assets" (
    set "DATA_ARG=--add-data assets;assets"
)

echo [BILGI] KuvixMacroPadStudio derleniyor...
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name "KuvixMacroPadStudio" ^
    --paths "src" ^
    %ICON_ARG% ^
    %DATA_ARG% ^
    "src\main_win.py"

if errorlevel 1 (
    echo [HATA] Derleme basarisiz oldu.
    exit /b 1
)

echo [TAMAM] Cikti: dist\KuvixMacroPadStudio.exe
endlocal