$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$versionFile = Join-Path $projectRoot "src\version.py"

Push-Location $projectRoot

try {
    # Read the version from the application's authoritative source.
    $versionContent = Get-Content $versionFile -Raw

    $match = [regex]::Match(
        $versionContent,
        'APP_VERSION\s*=\s*"(\d+\.\d+\.\d+)"'
    )

    if (-not $match.Success) {
        throw "Could not read APP_VERSION from src/version.py"
    }

    $version = $match.Groups[1].Value

    Write-Host "Building MycoHelper $version"

    # Generate the version definition used by NSIS.
    $versionInclude = Join-Path $PSScriptRoot "generated_version.nsh"

    Set-Content `
        -Path $versionInclude `
        -Value "!define APP_VERSION `"$version`"" `
        -Encoding UTF8

    # Build the application.
    python -m PyInstaller --clean --noconfirm MycoHelper.spec

    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller build failed."
    }

    # Generate the uninstall manifest.
    & "$PSScriptRoot\generate-uninstall-manifest.ps1"

    # Compile the installer.
    Push-Location $PSScriptRoot

    try {
        makensis setup.nsi

        if ($LASTEXITCODE -ne 0) {
            throw "NSIS build failed."
        }
    }
    finally {
        Pop-Location
    }

    Write-Host "Release build completed: $version"
}
finally {
    Pop-Location
}