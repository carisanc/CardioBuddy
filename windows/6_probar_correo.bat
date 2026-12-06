@echo off
REM Envia un correo de prueba con la configuracion del archivo .env
cd /d "%~dp0.."
set /p DESTINO=Correo de destino: 
python herramientas\probar_correo.py %DESTINO%
pause
