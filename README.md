# MycoHelper

MycoHelper is a desktop application for tracking mushroom cultivation projects.

The long-term goal is to help growers manage strains, cultures, grain spawn, substrate blocks, harvests, yields, and related notes and photos.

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