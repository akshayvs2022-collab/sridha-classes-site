$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw "Python launcher (py) not found. Install Python 3.10+ first." }
py --version
py -m pip install -r knowledge/ingestion/requirements.txt
Write-Host 'Ready. Example: py -m knowledge.ingestion.cli "C:\path\book.pdf" --output knowledge-output --workers 10'
