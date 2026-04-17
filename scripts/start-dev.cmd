@echo off
setlocal
call "%~dp0start-backend.cmd"
timeout /t 2 /nobreak >nul
call "%~dp0start-frontend.cmd"
echo.
echo Frontend: http://127.0.0.1:5173
echo Backend : http://127.0.0.1:8000
echo Docs    : http://127.0.0.1:8000/docs
