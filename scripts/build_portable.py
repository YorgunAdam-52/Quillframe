"""Create an unpacked Windows desktop folder; never compile or asar-package app sources."""
from pathlib import Path
import shutil,sys,subprocess,os
root=Path(__file__).resolve().parents[1]
out=root/'READY_TO_SHARE'/'Quillframe';stage=root/'READY_TO_SHARE'/'Quillframe-new'
if sys.platform!='win32':raise SystemExit('Windows build tool: run on Windows.')
if stage.exists():shutil.rmtree(stage)
if out.exists() and (out/'data').exists():raise SystemExit('Existing portable data found. Rename the old Quillframe folder before building. It will not be overwritten.')
electron=root/'node_modules'/'electron'/'dist';pdf=root/'node_modules'/'pdfjs-dist'/'build'
if not (electron/'electron.exe').is_file():raise SystemExit('Electron missing. npm install required.')
shutil.copytree(electron,stage);(stage/'electron.exe').rename(stage/'Quillframe.exe')
resources=stage/'resources';(resources/'default_app.asar').unlink(missing_ok=True)
app=resources/'app';app.mkdir();
for name in ('main.js','package.json','THIRD_PARTY_NOTICES.txt'):shutil.copy2(root/name,app/name)
shutil.copy2(root/'LICENSE',app/'LICENSE.txt')
shutil.copytree(root/'app',app/'app',ignore=shutil.ignore_patterns('vendor'))
shutil.copytree(root/'backend',app/'backend',ignore=shutil.ignore_patterns('__pycache__'))
vendor=app/'app'/'vendor';vendor.mkdir();
for name in ('pdf.min.mjs','pdf.worker.min.mjs'):shutil.copy2(pdf/name,vendor/name)
for name in ('cmaps','standard_fonts'): 
    src=root/'node_modules'/'pdfjs-dist'/name
    if src.exists():shutil.copytree(src,vendor/name)
license=root/'node_modules'/'pdfjs-dist'/'LICENSE'
if license.exists():shutil.copy2(license,vendor/'LICENSE-PDFJS.txt')
# Copy the existing standard Python installation as a visible runtime folder, no PyInstaller.
base=Path(sys.base_prefix);runtime=stage/'runtime'/'python';runtime.mkdir(parents=True)
for f in base.iterdir():
    if f.is_file() and (f.name.lower().startswith(('python','vcruntime','msvcp')) or f.name.lower().startswith('license')) and f.suffix.lower() in ('.exe','.dll','.txt','.zip','.pth'):shutil.copy2(f,runtime/f.name)
for d in ('DLLs','Lib'):
    if (base/d).exists():shutil.copytree(base/d,runtime/d,ignore=shutil.ignore_patterns('site-packages','__pycache__','test','tests','idlelib','tkinter','turtledemo'))
if not (runtime/'python.exe').is_file():raise SystemExit('Standard Windows Python runtime not found.')
subprocess.run([str(runtime/'python.exe'),'-I','-c','import sqlite3,ssl,urllib.request,xml.etree.ElementTree,zipfile; print("Python runtime OK")'],check=True)
shutil.copy2(root/'docs'/'PORTABLE_README.txt',stage/'README_TR.txt');(stage/'data').mkdir()
if out.exists():shutil.rmtree(out)
stage.rename(out);print('READY_TO_SHARE\\Quillframe\\Quillframe.exe')
