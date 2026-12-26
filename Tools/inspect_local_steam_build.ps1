[CmdletBinding()]
param(
    [string]$ExpectedBuildId = "26576233"
)

$ErrorActionPreference = "Stop"
$AppId = "945360"
$SteamRoots = [System.Collections.Generic.List[string]]::new()

function Add-SteamRoot {
    param([string]$Path)
    if ([string]::IsNullOrWhiteSpace($Path)) { return }
    $normalized = $Path.Trim().Trim('"') -replace '\\\\', '\'
    if (Test-Path -LiteralPath $normalized -PathType Container) {
        if (-not $SteamRoots.Contains($normalized)) {
            $SteamRoots.Add($normalized)
        }
    }
}

try {
    $steamReg = Get-ItemProperty -Path 'HKCU:\Software\Valve\Steam' -Name SteamPath
    Add-SteamRoot -Path ([string]$steamReg.SteamPath)
} catch {
    # Steam may be installed without this registry entry.
}

$programFilesX86 = [Environment]::GetEnvironmentVariable('ProgramFiles(x86)')
if (-not [string]::IsNullOrWhiteSpace($programFilesX86)) {
    Add-SteamRoot -Path (Join-Path $programFilesX86 'Steam')
}
$programFiles = [Environment]::GetEnvironmentVariable('ProgramFiles')
if (-not [string]::IsNullOrWhiteSpace($programFiles)) {
    Add-SteamRoot -Path (Join-Path $programFiles 'Steam')
}
if (-not [string]::IsNullOrWhiteSpace($env:LOCALAPPDATA)) {
    Add-SteamRoot -Path (Join-Path $env:LOCALAPPDATA 'Programs\Steam')
}

$knownRoots = @($SteamRoots.ToArray())
foreach ($root in $knownRoots) {
    $libraryFile = Join-Path $root 'steamapps\libraryfolders.vdf'
    if (-not (Test-Path -LiteralPath $libraryFile -PathType Leaf)) { continue }

    $vdf = Get-Content -LiteralPath $libraryFile -Raw
    foreach ($match in [regex]::Matches($vdf, '"path"\s+"([^"]+)"')) {
        Add-SteamRoot -Path $match.Groups[1].Value
    }
}

$manifests = [System.Collections.Generic.List[object]]::new()
foreach ($root in $SteamRoots) {
    $manifestPath = Join-Path $root "steamapps\appmanifest_$AppId.acf"
    if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) { continue }

    $manifest = Get-Content -LiteralPath $manifestPath -Raw
    $buildMatch = [regex]::Match($manifest, '(?m)^\s*"buildid"\s+"([^"]+)"')
    $installMatch = [regex]::Match($manifest, '(?m)^\s*"installdir"\s+"([^"]+)"')
    if (-not $buildMatch.Success -or -not $installMatch.Success) { continue }

    $installPath = Join-Path (Join-Path $root 'steamapps\common') $installMatch.Groups[1].Value
    $dataPath = Join-Path $installPath 'Among Us_Data'
    $metadataPath = Join-Path $dataPath 'il2cpp_data\Metadata\global-metadata.dat'
    $assemblyPath = Join-Path $installPath 'GameAssembly.dll'

    $manifests.Add([pscustomobject]@{
        BuildId = $buildMatch.Groups[1].Value
        InstallExists = Test-Path -LiteralPath $installPath -PathType Container
        MetadataExists = Test-Path -LiteralPath $metadataPath -PathType Leaf
        GameAssemblyExists = Test-Path -LiteralPath $assemblyPath -PathType Leaf
    })
}

if ($manifests.Count -eq 0) {
    Write-Output "AppId=$AppId"
    Write-Output "ExpectedBuildId=$ExpectedBuildId"
    Write-Output "InstallFound=NO"
    Write-Output "No matching Steam appmanifest was found in the detected Steam libraries."
    exit 2
}

$selected = $manifests | Where-Object { $_.BuildId -eq $ExpectedBuildId } | Select-Object -First 1
if ($null -eq $selected) {
    $selected = $manifests | Select-Object -First 1
}

$matchesTarget = $selected.BuildId -eq $ExpectedBuildId
Write-Output "AppId=$AppId"
Write-Output "ExpectedBuildId=$ExpectedBuildId"
Write-Output "InstalledBuildId=$($selected.BuildId)"
Write-Output "BuildIdMatch=$($matchesTarget.ToString().ToUpperInvariant())"
Write-Output "InstallDirectoryExists=$($selected.InstallExists.ToString().ToUpperInvariant())"
Write-Output "GlobalMetadataPresent=$($selected.MetadataExists.ToString().ToUpperInvariant())"
Write-Output "GameAssemblyPresent=$($selected.GameAssemblyExists.ToString().ToUpperInvariant())"
Write-Output "DetectedInstallCount=$($manifests.Count)"
Write-Output "This report reads Steam metadata only; it does not modify or upload game files."

if (-not $matchesTarget) { exit 1 }
if (-not $selected.InstallExists -or -not $selected.MetadataExists -or -not $selected.GameAssemblyExists) { exit 3 }
exit 0
