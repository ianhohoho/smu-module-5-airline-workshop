@echo off
rem Workshop shortcut; does not require GNU Make or compiler tools.
setlocal
pushd "%~dp0.." || exit /b 1
set "UV_BIN="
for /f "delims=" %%U in ('where uv 2^>nul') do if not defined UV_BIN set "UV_BIN=%%U"
if not defined UV_BIN if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV_BIN=%USERPROFILE%\.local\bin\uv.exe"
if not defined UV_BIN (
    echo Run powershell -File .\setup.ps1 once, then open a new Workshop terminal in VS Code.
    popd
    exit /b 127
)
rem Python passthrough is for the occasional instructor/test command.
if /I "%~1"=="python" goto python
"%UV_BIN%" run --locked workshop.py %*
goto done
:python
rem %* deliberately keeps the initial 'python' argument and all original quoting.
"%UV_BIN%" run --locked %*
:done
set "WORKSHOP_EXIT=%ERRORLEVEL%"
popd
exit /b %WORKSHOP_EXIT%
