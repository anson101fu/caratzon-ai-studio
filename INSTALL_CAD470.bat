@echo off
setlocal
set "ROOT=%USERPROFILE%\Documents\GitHub\caratzon-ai-studio\local"
set "PY=%ROOT%\CAD464_ENV\Scripts\python.exe"
echo CARATZON CAD470 pilot installer
echo Target: "%ROOT%"
if not exist "%PY%" (echo ERROR: existing CAD464 Python not found.& pause & exit /b 1)
if not exist "%~dp0local\install470.py" (echo ERROR: extract the entire ZIP first.& pause & exit /b 1)
echo Make sure no customer jobs are running.
choice /c YN /n /m "Continue installation? [Y/N] "
if errorlevel 2 exit /b 0
"%PY%" "%~dp0local\install470.py" "%ROOT%"
if errorlevel 1 (echo CAD470 NOT ENABLED. Existing CAD worker was not replaced unless success was printed.& pause & exit /b 1)
pause
