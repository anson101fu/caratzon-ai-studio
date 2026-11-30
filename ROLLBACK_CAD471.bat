@echo off
setlocal
set "ROOT=%USERPROFILE%\Documents\GitHub\caratzon-ai-studio\local"
set "PY=%ROOT%\CAD464_ENV\Scripts\python.exe"
echo CARATZON CAD471 smooth setting pilot
echo Target: "%ROOT%"
if not exist "%PY%" (echo ERROR: existing CAD464 Python not found.& pause & exit /b 1)
if not exist "%~dp0local\install471.py" (echo ERROR: extract entire ZIP first.& pause & exit /b 1)
echo Make sure no customer jobs are running.
choice /c YN /n /m "Continue? [Y/N] "
if errorlevel 2 exit /b 0
"%PY%" "%~dp0local\install471.py" "%ROOT%" rollback
if errorlevel 1 (echo CAD471 operation failed. Read error above.& pause & exit /b 1)
pause
