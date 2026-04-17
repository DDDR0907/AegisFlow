$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$frontendDir = Join-Path $root "frontend"
$logDir = Join-Path $root "data\logs"

New-Item -ItemType Directory -Force -Path $logDir | Out-Null

$stdout = Join-Path $logDir "frontend.out.log"
$stderr = Join-Path $logDir "frontend.err.log"

Push-Location $frontendDir
cmd.exe /c "start ""frontend"" /b npm.cmd run dev -- --host 127.0.0.1 --port 5173 1>> ""$stdout"" 2>> ""$stderr""" | Out-Null
Pop-Location
Start-Sleep -Seconds 2

[pscustomobject]@{
  service = "frontend"
  port = 5173
  url = "http://127.0.0.1:5173"
  stdout = $stdout
  stderr = $stderr
}
