
@echo off
title WebMorph Launcher

start "WebMorph Backend" cmd.exe /k "cd /d C:\Users\satya\OneDrive\Desktop\Simmy\AdaptUI\Backend && python -m uvicorn app.main:app --reload --port 8000"

timeout /t 3 /nobreak >nul

start "WebMorph Frontend" cmd.exe /k "cd /d C:\Users\satya\OneDrive\Desktop\Simmy\AdaptUI\Frontend && npm run dev -- --port 5174"

timeout /t 3 /nobreak >nul

start "" http://localhost:5174/
