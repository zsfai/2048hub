@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1 && set PY=python
if not defined PY where python3 >nul 2>&1 && set PY=python3
if not defined PY (
  echo Python not found. Install Python 3 and retry.
  exit /b 1
)
"%PY%" "%~dp0scripts\pack-release.py" %*
exit /b %ERRORLEVEL%