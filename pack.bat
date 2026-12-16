@echo off
setlocal
cd /d "%~dp0"
set "PY="
if exist "%USERPROFILE%\.local\bin\python3.12.exe" set "PY=%USERPROFILE%\.local\bin\python3.12.exe"
if not defined PY (
  where py >nul 2>&1 && py -3 -c "import sys" >nul 2>&1 && set "PY=py -3"
)
if not defined PY (
  where python >nul 2>&1 && python -c "import sys" >nul 2>&1 && set "PY=python"
)
if not defined PY (
  echo Python not found. Install Python 3 and retry.
  exit /b 1
)
%PY% "%~dp0scripts\pack-release.py" %*
exit /b %ERRORLEVEL%
