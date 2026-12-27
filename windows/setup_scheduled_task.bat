@echo off
setlocal
set "ROOT=%~dp0.."
set "PY=%ROOT%\asr-venv\Scripts\pythonw.exe"
if not exist "%PY%" set "PY=%ROOT%\asr-venv-gpu\Scripts\pythonw.exe"
if not exist "%PY%" set "PY=pythonw.exe"

schtasks /create /tn "recording-inbox" /tr "\"%PY%\" \"%ROOT%\run_launcher.py\"" /sc minute /mo 3 /f
if errorlevel 1 (
    echo Failed to install the Shandian Transcribe scheduled task. See the error above. 1>&2
    exit /b 1
)
echo.
echo Shandian Transcribe scheduled task installed.
echo Logs: %ROOT%\logs\run.out.log and %ROOT%\logs\run.err.log
endlocal
