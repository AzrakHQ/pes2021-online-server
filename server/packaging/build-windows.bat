@echo off
rem Builds dist\pes2021-server.exe on Windows (64-bit, Python 3.11 to 3.13). Needs mod\dinput8.dll (mod/build.sh).
setlocal
cd /d "%~dp0.."
if not exist mod\dinput8.dll (echo mod\dinput8.dll is missing. & exit /b 1)
if "%PY%"=="" (
  if not exist .venv-win\Scripts\python.exe py -3 -m venv .venv-win || exit /b 1
  .venv-win\Scripts\python -m pip install -q pyinstaller==6.22.3 msgpack==1.1.0 cryptography==44.0.1 pyopenssl==25.1.0 || exit /b 1
  set "PY=.venv-win\Scripts\python"
)
"%PY%" -m PyInstaller --noconfirm --clean --distpath dist --workpath build packaging\pes2021-server-windows.spec || exit /b 1
echo Done: %CD%\dist\pes2021-server.exe
