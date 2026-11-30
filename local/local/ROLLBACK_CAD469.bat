@echo off
setlocal
cd /d "%~dp0"
echo Ensure no jobs are running before restoring old module.
pause
if not exist "cad464.pre469.bak" goto fail
copy /y "cad464.pre469.bak" "cad464.py" >nul
if errorlevel 1 goto fail
echo Original CAD module restored.
pause
exit /b 0
:fail
echo Restore failed. No backup found or copy failed.
pause
exit /b 1
