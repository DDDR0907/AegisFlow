$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$logDir = Join-Path $root "data\logs"

New-Item -ItemType Directory -Force -Path $logDir | Out-Null

$stdout = Join-Path $logDir "backend.out.log"
$stderr = Join-Path $logDir "backend.err.log"

$pythonCode = "import sys; sys.path[:0]=['backend','.\\backend\\.deps']; import uvicorn; uvicorn.run('app.main:app', host='127.0.0.1', port=8000)"
$escapedCode = $pythonCode.Replace('"', '""')
Push-Location $root
cmd.exe /c "start ""backend"" /b py -3 -c ""$escapedCode"" 1>> ""$stdout"" 2>> ""$stderr""" | Out-Null
Pop-Location
Start-Sleep -Seconds 2

[pscustomobject]@{
  service = "backend"
  port = 8000
  url = "http://127.0.0.1:8000"
  stdout = $stdout
  stderr = $stderr
}
