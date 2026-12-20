# SRIDHA CLASSES — private local web server
# Binds ONLY to this laptop's Tailscale IP (not public internet or ordinary LAN).

$ErrorActionPreference = "Stop"
# Resolve the actual website root instead of blindly serving the folder that
# happens to contain this script. A valid root must contain both the homepage
# and the site's shared stylesheet; otherwise Python would show a directory list.
function Test-SridhaSiteRoot([string]$Path) {
  return (Test-Path -LiteralPath (Join-Path $Path "index.html") -PathType Leaf) -and
         (Test-Path -LiteralPath (Join-Path $Path "assets\styles.css") -PathType Leaf)
}

$candidates = [System.Collections.Generic.List[string]]::new()
$current = (Resolve-Path -LiteralPath $PSScriptRoot).Path
for ($i = 0; $i -lt 5 -and $current; $i++) {
  if (-not $candidates.Contains($current)) { $candidates.Add($current) }
  $parent = Split-Path -Parent $current
  if (-not $parent -or $parent -eq $current) { break }
  $current = $parent
}
# Also handle a launcher stored one level above the cloned repository.
foreach ($parentPath in @($candidates.ToArray())) {
  foreach ($child in @("sridha-classes-site", "website", "site", "public")) {
    $childPath = Join-Path $parentPath $child
    if ((Test-Path -LiteralPath $childPath -PathType Container) -and -not $candidates.Contains($childPath)) {
      $candidates.Add($childPath)
    }
  }
}

$siteRoot = $null
foreach ($candidate in $candidates) {
  if (Test-SridhaSiteRoot $candidate) { $siteRoot = $candidate; break }
}
if (-not $siteRoot) {
  Write-Host "SRIDHA homepage was not found. This launcher is not inside the website folder." -ForegroundColor Red
  Write-Host "Expected both index.html and assets\\styles.css in the website root." -ForegroundColor Yellow
  Write-Host "Open the cloned sridha-classes-site folder and run start-private.ps1 from there." -ForegroundColor Yellow
  exit 1
}
Set-Location -LiteralPath $siteRoot
Write-Host "Serving website folder: $siteRoot" -ForegroundColor Cyan
$siteUrl = "http://$($ip):8000/"
$tailscale = Get-Command "tailscale.exe" -ErrorAction SilentlyContinue
if (-not $tailscale) {
  $candidate = Join-Path $env:ProgramFiles "Tailscale\tailscale.exe"
  if (Test-Path $candidate) { $tailscale = @{ Source = $candidate } }
}
if (-not $tailscale) {
  Write-Host "Tailscale is not installed. Install it from https://tailscale.com/download/windows" -ForegroundColor Yellow
  exit 1
}

# Use the Tailscale IPv4 address confirmed for this laptop.
$configuredIp = "100.106.158.87"
$ipOutput = @(& $tailscale.Source ip -4 2>$null)
if ($LASTEXITCODE -ne 0 -or $ipOutput -notcontains $configuredIp) {
  Write-Host "Expected Tailscale address $configuredIp was not found on this device." -ForegroundColor Yellow
  Write-Host "Check that Tailscale is connected and that this device still has this IPv4 address." -ForegroundColor Yellow
  exit 1
}
$ip = $configuredIp

$python = Get-Command "py.exe" -ErrorAction SilentlyContinue
if ($python) {
  $pythonArgs = @("-3", "-m", "http.server", "8000", "--bind", $ip)
  Write-Host "SRIDHA CLASSES is available on this laptop and your Tailscale devices:"
  Write-Host $siteUrl -ForegroundColor Green
  Write-Host "Opening the website in your default browser..."
  $server = Start-Process -FilePath $python.Source -ArgumentList $pythonArgs -PassThru -NoNewWindow
  Start-Sleep -Seconds 2
  Start-Process $siteUrl
  Write-Host "Keep this window open while using the site. Press Ctrl+C to stop."
  try { Wait-Process -Id $server.Id } finally {
    if (-not $server.HasExited) { Stop-Process -Id $server.Id -Force }
  }
  exit $server.ExitCode
}

$python = Get-Command "python.exe" -ErrorAction SilentlyContinue
if ($python) {
  Write-Host "SRIDHA CLASSES is available on this laptop and your Tailscale devices:"
  Write-Host $siteUrl -ForegroundColor Green
  Write-Host "Opening the website in your default browser..."
  $server = Start-Process -FilePath $python.Source -ArgumentList @("-m", "http.server", "8000", "--bind", $ip) -PassThru -NoNewWindow
  Start-Sleep -Seconds 2
  Start-Process $siteUrl
  Write-Host "Keep this window open while using the site. Press Ctrl+C to stop."
  try { Wait-Process -Id $server.Id } finally {
    if (-not $server.HasExited) { Stop-Process -Id $server.Id -Force }
  }
  exit $server.ExitCode
}

Write-Host "Python 3 was not found. Install Python 3, then run this script again." -ForegroundColor Yellow
exit 1
