@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "F:\backup\windowsapps\installed\hermes\ool.ps1" %*
exit /b %ERRORLEVEL%

