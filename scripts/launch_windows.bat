@echo off
cd /d "%~dp0.." || exit /b 1
if exist "READY_TO_SHARE\Quillframe\Quillframe.exe" (start "" "READY_TO_SHARE\Quillframe\Quillframe.exe" & exit /b)
echo Ilk acilis icin program hazirlanacak.
call "%~dp0build_windows.bat"
