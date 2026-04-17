$ErrorActionPreference = "Stop"

$ports = @(8000, 5173)

foreach ($port in $ports) {
  $connections = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
  if (-not $connections) {
    Write-Output "No listening process found on port $port"
    continue
  }
  $pids = $connections | Select-Object -ExpandProperty OwningProcess -Unique
  foreach ($pid in $pids) {
    try {
      Stop-Process -Id $pid -Force -ErrorAction Stop
      Write-Output "Stopped pid=$pid on port $port"
    } catch {
      Write-Output "Skip pid=$pid on port $port: $($_.Exception.Message)"
    }
  }
}
