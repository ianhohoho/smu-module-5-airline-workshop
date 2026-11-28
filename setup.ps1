$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installing uv from Astral's official installer into your user account."
    Invoke-RestMethod https://astral.sh/uv/0.13.10/install.ps1 | Invoke-Expression
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}
uv sync --locked
if ($LASTEXITCODE -ne 0) { throw 'Dependency setup failed. Check the message above.' }
if (-not (Test-Path workspace)) {
    uv run workshop.py catch-up 0 --yes
    if ($LASTEXITCODE -ne 0) { throw 'Starter checkpoint setup failed. Check the message above.' }
}
uv run workshop.py doctor
if ($LASTEXITCODE -ne 0) { throw 'Workshop checks failed. Resolve the message above before continuing.' }
Write-Host "Close this terminal, then choose Terminal > New Terminal (Workshop)."
Write-Host "Next: make configure"
Write-Host "Then: make run"
