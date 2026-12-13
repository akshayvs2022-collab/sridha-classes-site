# SRIDHA CLASSES — private local web server
# Binds ONLY to this laptop's Tailscale IP (not public internet or ordinary LAN).

$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
$tailscale = Get-Command "tailscale.exe" -ErrorAction SilentlyContinue
if (-not $tailscale) {
  $candidate = Join-Path $env:ProgramFiles "Tailscale\tailscale.exe"
  if (Test-Path $candidate) { $tailscale = @{ Source = $candidate } }
}
if (-not $tailscale) {
  Write-Host "Tailscale is not installed. Install it from https://tailscale.com/download/windows" -ForegroundColor Yellow
  exit 1
}

$ipOutput = & $tailscale.Source ip -4 2>$null
$ip = ($ipOutput | Select-Object -First 1).Trim()
if ($LASTEXITCODE -ne 0 -or $ip -notmatch '^100\.(?:6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\.(?:[0-9]{1,3})\.(?:[0-9]{1,3})$') {
  Write-Host "Tailscale is installed but not connected. Open Tailscale and sign in first." -ForegroundColor Yellow
  exit 1
}

$python = Get-Command "py.exe" -ErrorAction SilentlyContinue
if ($python) {
  $pythonArgs = @("-3", "-m", "http.server", "8000", "--bind", $ip)
  Write-Host "SRIDHA CLASSES is available on this laptop and your Tailscale devices:"
  Write-Host "http://$($ip):8000" -ForegroundColor Green
  Write-Host "Keep this window open while using the site. Press Ctrl+C to stop."
  & $python.Source @pythonArgs
  exit $LASTEXITCODE
}

$python = Get-Command "python.exe" -ErrorAction SilentlyContinue
if ($python) {
  Write-Host "SRIDHA CLASSES is available on this laptop and your Tailscale devices:"
  Write-Host "http://$($ip):8000" -ForegroundColor Green
  Write-Host "Keep this window open while using the site. Press Ctrl+C to stop."
  & $python.Source -m http.server 8000 --bind $ip
  exit $LASTEXITCODE
}

Write-Host "Python 3 was not found. Install Python 3, then run this script again." -ForegroundColor Yellow
exit 1
