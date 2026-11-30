@echo off
setlocal
set "ROOT=%USERPROFILE%\Documents\GitHub\caratzon-ai-studio\local"
set "SRC=%~dp0local"
echo CARATZON CAD469a - installer preflight
 echo Target: "%ROOT%"
if not exist "%ROOT%\bridge.py" (echo ERROR: Cannot locate existing Bridge.& goto fail)
if not exist "%ROOT%\cad464.py" (echo ERROR: Missing cad464.py in existing local folder.& goto fail)
if not exist "%ROOT%\CAD464_ENV\Scripts\python.exe" (echo ERROR: Missing CAD464 Python environment.& goto fail)
if not exist "%ROOT%\CAD464_ENV\READY.txt" (echo ERROR: Missing CAD464_ENV\READY.txt. Existing CAD setup needs verification.& goto fail)
if not exist "%SRC%\cad469_candidate.py" (echo ERROR: Extract the whole ZIP before running this BAT. Missing cad469_candidate.py.& goto fail)
if not exist "%SRC%\test_cad469.py" (echo ERROR: Missing test_cad469.py in extracted ZIP.& goto fail)
if not exist "%SRC%\ROLLBACK_CAD469.bat" (echo ERROR: Missing rollback script in extracted ZIP.& goto fail)
echo Preflight passed. Ensure no customer jobs are running before continuing.
choice /c YN /n /m "Continue installation? [Y/N] "
if errorlevel 2 goto cancel
cd /d "%ROOT%" || goto fail
copy /y "%SRC%\cad469_candidate.py" "cad469_candidate.py" >nul || goto copyfail
copy /y "%SRC%\test_cad469.py" "test_cad469.py" >nul || goto copyfail
copy /y "%SRC%\ROLLBACK_CAD469.bat" "ROLLBACK_CAD469.bat" >nul || goto copyfail
"CAD464_ENV\Scripts\python.exe" test_cad469.py
if errorlevel 1 (echo ERROR: CAD469 sample test failed. Existing CAD module unchanged.& goto fail)
if not exist "cad464.pre469.bak" (
  copy /y "cad464.py" "cad464.pre469.bak" >nul
  if errorlevel 1 (echo ERROR: Could not back up current CAD module.& goto fail)
)
"CAD464_ENV\Scripts\python.exe" -c "import os, shutil; from pathlib import Path; p=Path('cad464.py'); q=Path('cad464.py.install469.tmp'); shutil.copyfile('cad469_candidate.py',q); os.replace(q,p)"
if errorlevel 1 (echo ERROR: Could not replace CAD module. Check permissions.& goto fail)
echo CAD469 INSTALLED.
echo Existing Bridge and ComfyUI may remain open.
pause
exit /b 0
:copyfail
echo ERROR: Could not copy installer files into target folder.
:fail
echo CAD469 NOT ENABLED by this installer. Keep existing services. Send screenshot of ERROR above.
pause
exit /b 1
:cancel
echo Cancelled. No installation changes made.
pause
exit /b 0
