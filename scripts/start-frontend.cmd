@echo off
setlocal
set "ROOT=%~dp0.."
set "LOGDIR=%ROOT%\data\logs"
if not exist "%LOGDIR%" mkdir "%LOGDIR%"
cd /d "%ROOT%\frontend"
start "frontend" /b npm.cmd run dev -- --host 127.0.0.1 --port 5173 1>> "%LOGDIR%\frontend.out.log" 2>> "%LOGDIR%\frontend.err.log"
echo frontend started at http://127.0.0.1:5173
