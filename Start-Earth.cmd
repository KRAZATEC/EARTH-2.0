@echo off
setlocal
cd /d "%~dp0"
if not exist "services\.venv\Scripts\python.exe" (
  uv sync --directory services --frozen --python 3.13
  if errorlevel 1 goto error
)
if not exist "apps\web\dist\index.html" (
  call npm ci --prefix apps/web
  if errorlevel 1 goto error
  call npm run build --prefix apps/web
  if errorlevel 1 goto error
)
cd services
echo Open http://127.0.0.1:8210 in your browser. Press Ctrl+C to stop.
.venv\Scripts\python.exe -m uvicorn earth.api:app --host 127.0.0.1 --port 8210
if not errorlevel 1 exit /b 0
:error
pause
exit /b 1
