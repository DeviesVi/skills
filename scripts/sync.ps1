$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$syncPy = Join-Path $scriptDir "sync.py"

if (Get-Command uv -ErrorAction SilentlyContinue) {
    & uv run python $syncPy @args
    exit $LASTEXITCODE
}

if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 $syncPy @args
    exit $LASTEXITCODE
}

if (Get-Command python -ErrorAction SilentlyContinue) {
    & python $syncPy @args
    exit $LASTEXITCODE
}

throw "Neither 'uv', 'py', nor 'python' was found in PATH."
