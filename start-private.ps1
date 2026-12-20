# SRIDHA CLASSES — private local web server
# Binds ONLY to this laptop's Tailscale IP (not public internet or ordinary LAN).

$ErrorActionPreference = "Stop"
# Resolve the website root. The homepage is the authoritative marker;
# the stylesheet is checked separately so a missing asset cannot hide the root.
function Test-SridhaSiteRoot([string]$Path) {
  return (Test-Path -LiteralPath (Join-Path $Path "index.html") -PathType Leaf)
}

$candidates = [System.Collections.Generic.List[string]]::new()
$current = (Resolve-Path -LiteralPath $PSScriptRoot).Path
for ($i = 0; $i -lt 6 -and $current; $i++) {
  if (-not $candidates.Contains($current)) { $candidates.Add($current) }
  $parent = Split-Path -Parent $current
  if (-not $parent -or $parent -eq $current) { break }
  $current = $parent
}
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
  Write-Host "Homepage file index.html was not found in the launcher folder or its nearby website folders." -ForegroundColor Red
  Write-Host "Launcher folder: $PSScriptRoot" -ForegroundColor Yellow
  Write-Host "Files currently in that folder:" -ForegroundColor Yellow
  Get-ChildItem -LiteralPath $PSScriptRoot -Force | Select-Object -First 30 Name, Mode
  Write-Host "This indicates the local folder is missing the website files or the repository is nested elsewhere." -ForegroundColor Yellow
  exit 1
}
$stylePath = Join-Path $siteRoot "assets\\styles.css"
if (-not (Test-Path -LiteralPath $stylePath -PathType Leaf)) {
  Write-Host "Warning: assets\\styles.css is missing from $siteRoot; continuing to serve the homepage for diagnosis." -ForegroundColor Yellow
}
Set-Location -LiteralPath $siteRoot
Write-Host "Serving website folder: $siteRoot" -ForegroundColor Cyan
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
$siteUrl = "http://$($ip):8000/"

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
