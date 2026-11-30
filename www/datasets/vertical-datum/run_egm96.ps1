param(
    [ValidateSet("convert", "verify")]
    [string]$Action = "convert",
    [string]$QgisRoot = "C:\Program Files\QGIS 3.40.11"
)

$ErrorActionPreference = "Stop"
$env:PATH = "$QgisRoot\bin;$env:PATH"
$python = Join-Path $QgisRoot "apps\Python312\python.exe"
$script = if ($Action -eq "convert") { "shift_egm96.py" } else { "verify_egm96.py" }
& $python (Join-Path $PSScriptRoot $script)
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
