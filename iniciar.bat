@echo off
REM Inicia AutoCore ERP con MongoDB (cadena en .env) y abre el navegador en la pantalla de ingreso.
REM Para usar SQLite sin internet: iniciar.bat sqlite
REM Si el servidor ya esta corriendo, solo abre el navegador.
cd /d "%~dp0"
title AutoCore ERP - servidor (no cierres esta ventana)
set DB_ENGINE=
if /i "%~1"=="sqlite" set DB_ENGINE=sqlite
if not defined DB_ENGINE if not exist ".env" (
    echo No se encontro el archivo .env con la conexion a MongoDB. Revisa la seccion 5.5 del README.
    echo Para probar sin MongoDB usa: iniciar.bat sqlite
    pause
    exit /b 1
)

netstat -ano | findstr /R /C:"127.0.0.1:8000 .*LISTENING" >nul
if %errorlevel%==0 (
    echo El servidor ya esta corriendo. Abriendo el navegador...
    start "" http://127.0.0.1:8000/login/
    timeout /t 3 /nobreak >nul
    exit /b 0
)

if not exist ".venv\Scripts\python.exe" (
    echo No se encontro el entorno virtual .venv. Revisa la seccion 5.3 del README.
    pause
    exit /b 1
)

if defined DB_ENGINE (echo Base de datos: SQLite local) else (echo Base de datos: MongoDB Atlas)
echo Iniciando AutoCore ERP en http://127.0.0.1:8000/login/
echo Deja esta ventana abierta mientras uses el sistema. Para apagarlo, cierrala.
start "" cmd /c "timeout /t 4 /nobreak >nul && start http://127.0.0.1:8000/login/"
".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
echo.
echo El servidor se detuvo. Si ves un error arriba, copialo y envialo.
pause
