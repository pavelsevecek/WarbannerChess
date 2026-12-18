param([string]$Godot = $env:GODOT)

$ErrorActionPreference = 'Stop'
if (-not $Godot) {
    $Godot = Get-Command godot.exe, godot4.exe -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1 -ExpandProperty Source
}
if (-not $Godot -or -not (Get-Command $Godot -CommandType Application -ErrorAction SilentlyContinue)) {
    throw 'Godot 4.8 not found. Pass -Godot, set GODOT to the executable path, or put godot.exe or godot4.exe on PATH.'
}

$dist = Join-Path $PSScriptRoot 'dist'
New-Item -ItemType Directory -Force $dist | Out-Null
$archive = Join-Path $PSScriptRoot 'bundle\stockfish-19.zip'
$sha256 = '3c8bf1f9ea66a09350a40df4f632288285ac206d99f33ab5842c408fc30b48a7'
$zip = $archive
if (-not (Test-Path -LiteralPath $archive)) {
    Write-Host 'Downloading Stockfish 19 for Windows x64...'
    $zip = Join-Path $dist 'stockfish-19.zip.part'
    $url = 'https://github.com/official-stockfish/Stockfish/releases/download/sf_19/stockfish-windows-x86-64-universal.zip'
    Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $zip
}
if ((Get-FileHash -LiteralPath $zip).Hash -ne $sha256) {
    throw "Unexpected Stockfish checksum. Move '$zip' aside and run the build again."
}
if ($zip -ne $archive) {
    New-Item -ItemType Directory -Force (Split-Path $archive) | Out-Null
    Move-Item -LiteralPath $zip -Destination $archive
}

$output = Join-Path $dist 'Warbanner Chess.exe'
$temp = Join-Path $dist "Warbanner Chess-$PID.exe"

Write-Host 'Importing assets...'
& $Godot --headless --quiet --path $PSScriptRoot --import | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'Godot asset import failed.' }

# Keep the previous build until Godot has produced a new executable.
Write-Host 'Exporting Warbanner Chess for Windows x64...'
& $Godot --headless --quiet --path $PSScriptRoot --export-release 'Windows Desktop' $temp | Out-Host
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $temp -PathType Leaf)) {
    throw 'Godot export failed. Check the errors above and the Godot 4.8 Windows export templates.'
}
# Windows locks a running game. Leave an identical executable in place.
if ((Test-Path -LiteralPath $output) -and (Get-FileHash -LiteralPath $output).Hash -eq (Get-FileHash -LiteralPath $temp).Hash) {
    Remove-Item -LiteralPath $temp
    Write-Host "Already up to date: $output"
    return
}
try {
    Move-Item -LiteralPath $temp -Destination $output -Force
} catch {
    throw "Built '$temp' but could not replace '$output'. Close Warbanner Chess and retry. $($_.Exception.Message)"
}
Write-Host "Built $output"
