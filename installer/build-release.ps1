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

    # Generate Windows executable metadata from APP_VERSION.
    $versionParts = $version.Split(".")

    $major = [int]$versionParts[0]
    $minor = [int]$versionParts[1]
    $patch = [int]$versionParts[2]

    $fileVersion = "$version.0"

    $exeVersionPath = Join-Path $PSScriptRoot "exe_version.txt"

    $versionResource = @"
    VSVersionInfo(
        ffi=FixedFileInfo(
            filevers=($major, $minor, $patch, 0),
            prodvers=($major, $minor, $patch, 0),
            mask=0x3f,
            flags=0x0,
            OS=0x40004,
            fileType=0x1,
            subtype=0x0,
            date=(0, 0)
        ),
        kids=[
            StringFileInfo([
                StringTable(
                    '040904B0',
                    [
                        StringStruct('CompanyName', ''),
                        StringStruct('FileDescription', 'MycoHelper'),
                        StringStruct('FileVersion', '$fileVersion'),
                        StringStruct('InternalName', 'MycoHelper'),
                        StringStruct('OriginalFilename', 'MycoHelper.exe'),
                        StringStruct('ProductName', 'MycoHelper'),
                        StringStruct('ProductVersion', '$version')
                    ]
                )
            ]),
            VarFileInfo([VarStruct('Translation', [1033, 1200])])
        ]
    )
"@

    Set-Content `
        -Path $exeVersionPath `
        -Value $versionResource `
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