@echo off
cd /d "%~dp0"
if exist "READY_TO_SHARE\Quillframe\Quillframe.exe" (start "" "READY_TO_SHARE\Quillframe\Quillframe.exe" & exit /b)
echo Ilk acilis icin program hazirlanacak.
call QUILLFRAME_HAZIRLA.bat
