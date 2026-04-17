@echo off
setlocal
set "ROOT=%~dp0.."
set "LOGDIR=%ROOT%\data\logs"
if not exist "%LOGDIR%" mkdir "%LOGDIR%"
cd /d "%ROOT%"
start "backend" /b py -3 -c "import sys; sys.path[:0]=['backend','.\\backend\\.deps']; import uvicorn; uvicorn.run('app.main:app', host='127.0.0.1', port=8000)" 1>> "%LOGDIR%\backend.out.log" 2>> "%LOGDIR%\backend.err.log"
echo backend started at http://127.0.0.1:8000
