CAD469a installer-only fix
Extract the entire ZIP to any ordinary folder. Double-click INSTALL_CAD469a.bat at the top level.
The installer targets %USERPROFILE%\Documents\GitHub\caratzon-ai-studio\local, checks prerequisites, copies the three supporting files, runs the original CAD469 tests, backs up cad464.py, and replaces it only after tests pass.
No GitHub update, no new dependencies, no Bridge restart required when using the existing V4.6.4 subprocess CAD route. Stop customer generation before proceeding.
If ERROR appears, keep services running and share the error text. Do not manually create READY.txt. Windows execution has not been tested in this environment.
