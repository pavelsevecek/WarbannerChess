param(
    [string]$Godot = $env:GODOT,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Subfolder
)

$ErrorActionPreference = 'Stop'
if (-not $Godot) {
    $Godot = Get-Command godot.exe, godot4.exe -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1 -ExpandProperty Source
}
if (-not $Godot -or -not (Get-Command $Godot -CommandType Application -ErrorAction SilentlyContinue)) {
    throw 'Godot 4.8 not found. Pass -Godot, set GODOT to the executable path, or put godot.exe or godot4.exe on PATH.'
}

Add-Type -AssemblyName System.IO.Compression.FileSystem
$documents = 'README.md', 'LICENSE', 'LICENSE-ASSETS', 'LICENSE-CC0', 'THIRD_PARTY_NOTICES.md'
$stockfish = 'bundle/stockfish-19.zip'

function New-SourceArchive([string]$Path) {
    # Capture the working files used by Godot, even when building outside a Git checkout.
    $files = $documents + @(
        'project.godot', 'default_bus_layout.tres', 'export_presets.cfg',
        'Build Warbanner Chess.cmd', 'build.ps1',
        '.gitignore', '.gitmodules', 'third_party/.gdignore', 'third_party/godot_notices.gd',
        $stockfish
    )
    foreach ($folder in 'art', 'assets', 'docs', 'game', 'tests', 'tools') {
        $files += Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot $folder) -Recurse -File -Force |
            Where-Object { $_.FullName -notmatch '\\__pycache__\\|\.blend\d|\.py[co]$' } |
            ForEach-Object { $_.FullName.Substring($PSScriptRoot.Length + 1).Replace('\', '/') }
    }

    $source = [IO.Compression.ZipFile]::Open($Path, 'Create')
    try {
        foreach ($file in $files) {
            $inputPath = Join-Path $PSScriptRoot $file
            # Avoid recompressing the large, already compressed assets and engine archive.
            $level = if ($file -match '\.(blend|png|ogg|zip)$') { 'NoCompression' } else { 'Fastest' }
            [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($source, $inputPath, $file, $level) | Out-Null
        }
    } finally {
        $source.Dispose()
    }
}

$dist = Join-Path $PSScriptRoot 'dist'
if ($Subfolder) { $dist = Join-Path $dist $Subfolder }
New-Item -ItemType Directory -Force $dist | Out-Null
$archive = Join-Path $PSScriptRoot $stockfish
$sha256 = '3c8bf1f9ea66a09350a40df4f632288285ac206d99f33ab5842c408fc30b48a7'
$zip = $archive
if (-not (Test-Path -LiteralPath $archive)) {
    Write-Host 'Downloading Stockfish 19 for Windows x64...'
    New-Item -ItemType Directory -Force (Split-Path $archive) | Out-Null
    $zip = "$archive.part"
    $url = 'https://github.com/official-stockfish/Stockfish/releases/download/sf_19/stockfish-windows-x86-64-universal.zip'
    Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $zip
}
if ((Get-FileHash -LiteralPath $zip).Hash -ne $sha256) {
    throw "Unexpected Stockfish checksum. Move '$zip' aside and run the build again."
}
if ($zip -ne $archive) {
    Move-Item -LiteralPath $zip -Destination $archive
}

Write-Host 'Importing assets...'
& $Godot --headless --quiet --path $PSScriptRoot --import | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'Godot asset import failed.' }

# Finish the export and all accompanying files before replacing the previous build.
$stage = New-Item -ItemType Directory -Path (Join-Path $dist ".build-$PID")
try {
    $temp = Join-Path $stage.FullName 'Warbanner Chess.exe'
    Write-Host 'Exporting Warbanner Chess for Windows x64...'
    & $Godot --headless --quiet --path $PSScriptRoot --export-release 'Windows Desktop' $temp | Out-Host
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $temp -PathType Leaf)) {
        throw 'Godot export failed. Check the errors above and the Godot 4.8 Windows export templates.'
    }

    Write-Host 'Collecting licenses and credits...'
    foreach ($file in $documents) {
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot $file) -Destination $stage.FullName
    }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'docs') -Destination $stage.FullName -Recurse -Force
    $engine = [IO.Compression.ZipFile]::OpenRead($archive)
    try {
        [IO.Compression.ZipFileExtensions]::ExtractToFile($engine.GetEntry('stockfish/AUTHORS'),
            (Join-Path $stage.FullName 'STOCKFISH_AUTHORS.txt'))
    } finally {
        $engine.Dispose()
    }
    $notices = Join-Path $stage.FullName 'GODOT_LICENSES.txt'
    & $Godot --headless --quiet --path $PSScriptRoot --quit --script res://third_party/godot_notices.gd -- $notices | Out-Host
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $notices -PathType Leaf)) {
        throw 'Could not export Godot license notices.'
    }

    Write-Host 'Packaging the game source, editable art and Stockfish...'
    New-SourceArchive (Join-Path $stage.FullName 'Warbanner Chess Source.zip')

    # Windows locks a running game. Always refresh the accompanying files.
    $output = Join-Path $dist 'Warbanner Chess.exe'
    if ((Test-Path -LiteralPath $output) -and (Get-FileHash -LiteralPath $output).Hash -eq (Get-FileHash -LiteralPath $temp).Hash) {
        Remove-Item -LiteralPath $temp
        Write-Host "Already up to date: $output"
    } else {
        try {
            Move-Item -LiteralPath $temp -Destination $output -Force
        } catch {
            throw "Could not replace '$output'. Close Warbanner Chess and retry. $($_.Exception.Message)"
        }
    }
    Copy-Item -LiteralPath (Join-Path $stage.FullName 'docs') -Destination $dist -Recurse -Force
    Get-ChildItem -LiteralPath $stage.FullName -File | Move-Item -Destination $dist -Force
} finally {
    Remove-Item -LiteralPath $stage.FullName -Recurse -Force
}
Write-Host "Built Windows distribution in $dist"
