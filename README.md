## MycoHelper

MycoHelper is a desktop app for tracking mushroom grow projects, from initial cultures and inoculation through fruiting and harvest.  
Features include colonization and fruiting containers, attaching photos, and reviewing project history.  
All records are stored locally, with configurable data backup and restore.  
Current release: v0.1.0  

![MycoHelper main window showing mushroom cultivation projects](docs/images/MycoHelper-Screenshot-0-1-0.png)

### Install on Windows

1. Open the [Releases page](../../releases) and choose the most recent.
2. Download the executable setup file from the release assets.
3. Run the installer, then launch MycoHelper from its desktop shortcut.

MycoHelper stores cultivation records and photographs in your local application-data folder, separately from the installed program. Use **File → Settings** to choose a backup folder, and **File → Backup** to create a backup ZIP. Keep an independent copy of important backups.

**Release status:** v0.1.0 is a dev release intended for personal use and testing. This version runs on Windows. I hope to extend future versions to other platforms.

### Technology
- Python 3.13
- PySide6
- SQLite
- PyInstaller
- NSIS


### Run from source

If you prefer to build the app from source yourself, read on.

These instructions assume **Windows**, **Python 3.13**, and a clone of this repository. From the repository root, open PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/main.py
```

If your PowerShell execution policy blocks activation, use the virtual environment's Python directly instead:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/main.py
```

### Build the Windows installer

Install the project's Python dependencies, including PyInstaller, and install **NSIS** so that `makensis` is available on your PATH. From the repository root, with the virtual environment active, run:

```powershell
.\installer\build-release.ps1
```

The build script reads the version from `src/version.py`, packages the application using `MycoHelper.spec`, generates installer metadata and the uninstall manifest, and compiles `installer/MycoHelperSetup.exe`.

To run the automated tests before building:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -p "test_*.py" -v
```

The installer and build outputs are generated binaries for Windows, not source files. 
