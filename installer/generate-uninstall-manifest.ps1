# Run from the repository root after building dist\MycoHelper.
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$dist = Join-Path $projectRoot 'dist\MycoHelper'
$output = Join-Path $PSScriptRoot 'generated_uninstall.nsh'

if (-not (Test-Path -LiteralPath (Join-Path $dist 'MycoHelper.exe') -PathType Leaf)) {
    throw "Missing packaged executable: $dist\MycoHelper.exe. Build first."
}

$files = @(Get-ChildItem -LiteralPath $dist -Recurse -File)
if ($files.Count -eq 0) { throw 'Distribution is empty.' }
$lines = [System.Collections.Generic.List[string]]::new()
$lines.Add('; Generated from dist\MycoHelper. Do not edit manually.')
$lines.Add('; Delete only files included in this installer build.')
foreach ($file in $files) {
    $relative = $file.FullName.Substring($dist.Length).TrimStart([char]'\')
    if ($relative.Contains('$') -or $relative.Contains('"') -or $relative.Contains("`n")) {
        throw "Unsupported filename for NSIS manifest: $relative"
    }
    $lines.Add(('Delete "$INSTDIR\{0}"' -f $relative))
}
$directories = @(Get-ChildItem -LiteralPath $dist -Recurse -Directory | Sort-Object @{Expression={$_.FullName.Length};Descending=$true})
foreach ($directory in $directories) {
    $relative = $directory.FullName.Substring($dist.Length).TrimStart([char]'\')
    if ($relative.Contains('$') -or $relative.Contains('"') -or $relative.Contains("`n")) {
        throw "Unsupported directory name for NSIS manifest: $relative"
    }
    $lines.Add(('RMDir "$INSTDIR\{0}"' -f $relative))
}
$lines.Add('Delete "$INSTDIR\Uninstall.exe"')
$lines.Add('RMDir "$INSTDIR"')
[System.IO.File]::WriteAllLines($output, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Host "Generated $output with $($files.Count) packaged files."
