# Installation — Windows

## Portable preview (recommended)

1. Open [Releases](https://github.com/YorgunAdam-52/Quillframe/releases) and choose the Windows x64 portable ZIP, not the source archive.
2. Extract the complete Quillframe folder into a writable directory.
3. Run `Quillframe.exe`. Node.js, Python and Git are not separate prerequisites.

The preview is unsigned. Verify the published SHA-256 checksum if desired: in PowerShell run `Get-FileHash -Algorithm SHA256 "path-to-zip"` and compare with the accompanying .sha256 file. A matching hash confirms file integrity against that published value, not publisher identity or absence of malware.

Keep the entire application directory together. The editable source is under `resources/app/`. Your local campaign data is in `data/`; preserve this folder, including `bestiary_packs/`, and do not share it publicly. Before upgrading, close Quillframe, back up data, extract the new version separately, and transfer the backup into the new installation. Keep the old installation until the new one is verified.

## Build from source

Install Node.js LTS and standard Python 3.10+ with PATH enabled, then download or clone the repository. Run `scripts/build_windows.bat` from the extracted project (or double-click the script). It prepares the visible runtime directory at `READY_TO_SHARE/Quillframe/`. Open its `Quillframe.exe` or use `scripts/launch_windows.bat` in the source checkout. Internet is needed for the initial build.

If preparation fails, see `HAZIRLAMA_LOG.txt` in the repository root. The Windows CI workflow builds and checks the package automatically; interactive desktop testing is still pending.

[Turkish guide](INSTALLATION_TR.md) · [Home](index.html)
