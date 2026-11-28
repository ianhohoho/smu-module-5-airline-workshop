$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installing uv from Astral's official installer into your user account."
    Invoke-RestMethod https://astral.sh/uv/0.13.10/install.ps1 | Invoke-Expression
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}
uv sync --locked
if ($LASTEXITCODE -ne 0) { throw 'Dependency setup failed. Check the message above.' }
if (-not (Test-Path workspace)) { uv run workshop.py catch-up 0 --yes }
uv run workshop.py doctor
Write-Host "Next: uv run workshop.py configure"
Write-Host "Then: uv run workshop.py run"
