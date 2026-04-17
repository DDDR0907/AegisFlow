@echo off
setlocal
for %%P in (8000 5173) do (
  for /f "tokens=5" %%I in ('netstat -ano ^| findstr ":%%P .*LISTENING"') do (
    taskkill /PID %%I /F >nul 2>nul
    echo stopped pid %%I on port %%P
  )
)
