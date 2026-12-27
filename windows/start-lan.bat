@echo off
cd /d "%~dp0"
pes2021-server.exe --lan %*
if errorlevel 1 pause
