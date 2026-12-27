@echo off
rem Erlaubt Verbindungen zum Server, aber nur aus dem eigenen Subnetz. "firewall.bat weg" entfernt die Regel.
net session >nul 2>&1 || (echo Bitte per Rechtsklick "Als Administrator ausfuehren". & pause & exit /b 1)
netsh advfirewall firewall delete rule name="PES 2021 Server (LAN)" >nul
if /i "%~1"=="weg" (echo Regel entfernt. & pause & exit /b 0)
netsh advfirewall firewall add rule name="PES 2021 Server (LAN)" dir=in action=allow profile=any remoteip=localsubnet program="%~dp0pes2021-server.exe" || (echo Regel konnte nicht angelegt werden. & pause & exit /b 1)
echo Fertig.
pause
