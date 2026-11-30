$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$remote = 'https://github.com/YorgunAdam-52/Quillframe.git'
$work = Join-Path ([System.IO.Path]::GetTempPath()) ('quillframe-publish-' + [guid]::NewGuid().ToString('N'))
function RunGit { param([string[]]$GitArgs) & git @GitArgs; if ($LASTEXITCODE -ne 0) { throw "Git failed: $($GitArgs -join ' ')" } }
$files = @('package.json','LICENSE.txt','LICENSE','main.js','QUILLFRAME_HAZIRLA.bat','TEST_REPORT.md','README.md','.gitignore','GITHUB_YAYINLA.bat','QUILLFRAME_AC.bat','build_portable.py','THIRD_PARTY_NOTICES.txt','README_TR.txt')
$dirs = @('app','backend','tests','docs','scripts')
try {
  RunGit @('clone','--branch','main','--single-branch',$remote,$work)
  # Only copy known source paths. Do not copy local runtime or user data.
  foreach ($f in $files) { Copy-Item -LiteralPath (Join-Path $root $f) -Destination (Join-Path $work $f) -Force }
  foreach ($d in $dirs) {
    $src=Join-Path $root $d
    Get-ChildItem -LiteralPath $src -File -Recurse -Force | ForEach-Object {
      $rel=$_.FullName.Substring($root.Length+1)
      if ($rel -match '(^|[\\/])(data|cache|bestiary_packs|node_modules|vendor|__pycache__|READY_TO_SHARE)([\\/]|$)' -or $_.Name -match '^(\.env(\..*)?)$' -or $_.Extension -match '^\.(pdf|docx|zip|rar|db|sqlite|log|key|pem|pyc|qframe)$') { return }
      $dest=Join-Path $work $rel
      New-Item -ItemType Directory -Path (Split-Path -Parent $dest) -Force | Out-Null
      Copy-Item -LiteralPath $_.FullName -Destination $dest -Force
    }
  }
  RunGit @('-C',$work,'add','--','.gitignore','LICENSE','LICENSE.txt','README.md','README_TR.txt','THIRD_PARTY_NOTICES.txt','package.json','main.js','build_portable.py','QUILLFRAME_HAZIRLA.bat','QUILLFRAME_AC.bat','GITHUB_YAYINLA.bat','TEST_REPORT.md','app','backend','tests','docs','scripts')
  RunGit @('-C',$work,'diff','--cached','--stat')
  $answer=Read-Host 'Publish listed files to PUBLIC YorgunAdam-52/Quillframe? Type YES'
  if ($answer -cne 'YES') { Write-Host 'Cancelled.'; exit 2 }
  & git -C $work diff --cached --quiet
  if ($LASTEXITCODE -eq 1) { RunGit @('-C',$work,'commit','-m','Publish Quillframe v2.3.0 application source') }
  elseif ($LASTEXITCODE -ne 0) { throw 'Cannot inspect staged files' }
  RunGit @('-C',$work,'push','origin','main')
  Write-Host 'https://github.com/YorgunAdam-52/Quillframe'
} catch { Write-Error $_; exit 1 } finally { if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force } }
