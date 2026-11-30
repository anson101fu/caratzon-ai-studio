@echo off
setlocal
cd /d "%~dp0"
echo CARATZON CAD469 - round solitaire bearing pilot
if not exist "CAD464_ENV\Scripts\python.exe" goto fail
if not exist "CAD464_ENV\READY.txt" goto fail
if not exist "cad464.py" goto fail
if not exist "cad469_candidate.py" goto fail
if not exist "test_cad469.py" goto fail
echo Ensure no customers are generating jobs before continuing.
pause
"CAD464_ENV\Scripts\python.exe" test_cad469.py
if errorlevel 1 goto fail
if not exist "cad464.pre469.bak" (
 copy /y "cad464.py" "cad464.pre469.bak" >nul
 if errorlevel 1 goto fail
)
copy /y "cad469_candidate.py" "cad464.py" >nul
if errorlevel 1 goto rollback
echo CAD469 INSTALLED. Existing Bridge and ComfyUI may remain open.
echo Samples: CAD469_TEST\
pause
exit /b 0
:rollback
copy /y "cad464.pre469.bak" "cad464.py" >nul
:fail
echo CAD469 NOT ENABLED. Keep existing services and send this window screenshot.
pause
exit /b 1
