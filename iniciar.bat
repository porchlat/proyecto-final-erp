@echo off
REM Inicia AutoCore ERP en modo SQLite y abre el navegador.
cd /d "%~dp0"
set DB_ENGINE=sqlite
start "" cmd /c "timeout /t 3 /nobreak >nul && start http://127.0.0.1:8000"
".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
pause
