@echo off
setlocal
cd /d "%~dp0"
where git >nul 2>&1 || (echo Git for Windows gerekli: https://git-scm.com/download/win & pause & exit /b 1)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\publish-existing.ps1"
if errorlevel 1 (echo Yayin tamamlanamadi. Yukaridaki mesaji kontrol et. & pause & exit /b 1)
echo Kaynak kodu GitHub'a gonderildi.
pause
