# SRIDHA CLASSES — private local web server
# Binds ONLY to this laptop's Tailscale IP (not public internet or ordinary LAN).

$ErrorActionPreference = "Stop"
# Resolve the actual website root instead of blindly serving the folder that
# happens to contain this script. A valid root must contain both the homepage
# and the site's shared stylesheet; otherwise Python would show a directory list.
function Test-SridhaSiteRoot([string]$Path) {
  return (Test-Path -LiteralPath (Join-Path $Path "index.html") -PathType Leaf) -and
         (Test-Path -LiteralPath (Join-Path $Path "assets\\styles.css") -PathType Leaf)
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
