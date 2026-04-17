$ErrorActionPreference = "Stop"

$backend = & (Join-Path $PSScriptRoot "start-backend.ps1")
$frontend = & (Join-Path $PSScriptRoot "start-frontend.ps1")

@($backend, $frontend)
