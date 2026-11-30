@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
set "LOG=%~dp0HAZIRLAMA_LOG.txt"
>"%LOG%" echo Quillframe 2.3.0 Bilingual UI - %DATE% %TIME%
set "STEP=Ortam kontrolu"
where npm >>"%LOG%" 2>&1
if errorlevel 1 goto fail
where node >>"%LOG%" 2>&1
if errorlevel 1 goto fail
where python >>"%LOG%" 2>&1
if errorlevel 1 goto fail
node --version >>"%LOG%" 2>&1
call npm --version >>"%LOG%" 2>&1
python --version >>"%LOG%" 2>&1
set "ELECTRON_SKIP_BINARY_DOWNLOAD="
set "ELECTRON_RUN_AS_NODE="
set "ELECTRON_OVERRIDE_DIST_PATH="
set "STEP=npm paketleri"
echo [1/4] Electron ve PDF paketleri kuruluyor...
if exist "node_modules\electron\package.json" goto existing
call npm install --save-exact electron@latest --no-audit --no-fund >>"%LOG%" 2>&1
if errorlevel 1 goto fail
goto binary
:existing
call npm install --no-audit --no-fund >>"%LOG%" 2>&1
if errorlevel 1 goto fail
:binary
set "STEP=Electron EXE indirme"
echo [2/4] Electron calisma dosyalari kontrol ediliyor...
if exist "node_modules\electron\dist\electron.exe" goto verify
if not exist "node_modules\.bin\install-electron.cmd" goto legacy
echo Electron EXE indiriliyor. >>"%LOG%"
call "node_modules\.bin\install-electron.cmd" >>"%LOG%" 2>&1
if exist "node_modules\electron\dist\electron.exe" goto verify
:legacy
if not exist "node_modules\electron\install.js" goto cli
node "node_modules\electron\install.js" >>"%LOG%" 2>&1
if exist "node_modules\electron\dist\electron.exe" goto verify
:cli
if not exist "node_modules\.bin\electron.cmd" goto fail
call "node_modules\.bin\electron.cmd" --version >>"%LOG%" 2>&1
if errorlevel 1 goto fail
:verify
if not exist "node_modules\electron\dist\electron.exe" goto fail
set "STEP=Electron calisma testi"
echo [3/4] Electron EXE ve PDF dosyalari dogrulaniyor...
call "node_modules\.bin\electron.cmd" --version >>"%LOG%" 2>&1
if errorlevel 1 goto fail
if not exist "node_modules\pdfjs-dist\build\pdf.min.mjs" goto fail
if not exist "node_modules\pdfjs-dist\build\pdf.worker.min.mjs" goto fail
set "STEP=Acik klasor olusturma"
echo [4/4] Quillframe acik klasoru olusturuluyor...
python -u build_portable.py >>"%LOG%" 2>&1
if errorlevel 1 goto fail
if not exist "READY_TO_SHARE\Quillframe\Quillframe.exe" goto fail
if not exist "READY_TO_SHARE\Quillframe\resources\app\app\index.html" goto fail
if not exist "READY_TO_SHARE\Quillframe\runtime\python\python.exe" goto fail
>>"%LOG%" echo BUILD BASARILI
echo.
echo BASARILI: READY_TO_SHARE\Quillframe\Quillframe.exe
explorer "%~dp0READY_TO_SHARE\Quillframe"
pause
exit /b 0
:fail
>>"%LOG%" echo HATA ASAMASI: %STEP%
echo.
type "%LOG%"
echo.
echo HATA: %STEP%
echo Hazirlama tamamlanamadi. HAZIRLAMA_LOG.txt dosyasini gonder.
pause
exit /b 1
