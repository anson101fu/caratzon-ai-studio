@echo off
setlocal
set "ROOT=%USERPROFILE%\Documents\GitHub\caratzon-ai-studio\local"
if not exist "%ROOT%\cad464.pre470.bak" (echo ERROR: backup not found.& pause & exit /b 1)
echo Make sure no customer jobs are running.
choice /c YN /n /m "Restore CAD469? [Y/N] "
if errorlevel 2 exit /b 0
"%ROOT%\CAD464_ENV\Scripts\python.exe" -c "import os,shutil; from pathlib import Path; p=Path(os.environ['ROOT']); t=p/'cad464.rollback470.tmp'; shutil.copyfile(p/'cad464.pre470.bak',t); os.replace(t,p/'cad464.py')"
if errorlevel 1 (echo ERROR: rollback failed.& pause & exit /b 1)
echo CAD469 restored.
pause
