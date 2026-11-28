# MycoHelper

MycoHelper will be a desktop application for tracking mycology cultivation projects.

## Technology

- Python 3.13
- PySide6
- SQLite
- PyInstaller
- NSIS

## Development Setup

Create a virtual environment:

```powershell
python -m venv .venv
```

### Activate it
```powershell
.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r requirements.txt
```

### Run the application

```powershell
python src/main.py
```

## Building

### Build the application

```powershell
pyinstaller --windowed --name MycoHelper src/main.py
```

### Build the installer

```powershell
makensis installer\setup.nsi
```