param(
    [string]$Destination,
    [ValidateSet("copy", "link")]
    [string]$Mode = "copy",
    [switch]$DryRun,
    [switch]$AllPlatforms
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$syncPs1 = Join-Path $scriptDir "sync.ps1"

$syncArgs = @("--target", "codex", "--mode", $Mode)
if ($Destination) {
    $syncArgs += @("--destination", $Destination)
}
if ($DryRun) {
    $syncArgs += "--dry-run"
}
if ($AllPlatforms) {
    $syncArgs += "--all-platforms"
}

& $syncPs1 @syncArgs
exit $LASTEXITCODE
