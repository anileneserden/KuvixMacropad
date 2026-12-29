@echo off
setlocal

cd /d "%~dp0\.."

if not exist "assets\icon.ico" (
    echo [HATA] assets\icon.ico bulunamadi.
    exit /b 1
)

if exist "build\windows" rmdir /s /q "build\windows"
if exist "KuvixMacroPadStudio.spec" del /q "KuvixMacroPadStudio.spec"

python -m PyInstaller --clean --noconfirm --onefile --windowed --name KuvixMacroPadStudio --icon "assets\icon.ico" --add-data "assets\icon.png;." --add-data "assets\icon.ico;." --distpath "dist\windows" --workpath "build\windows" src\main_win.py

if errorlevel 1 (
    echo [HATA] Derleme basarisiz oldu.
    exit /b 1
)

echo [TAMAM] dist\windows\KuvixMacroPadStudio.exe hazir.
endlocal