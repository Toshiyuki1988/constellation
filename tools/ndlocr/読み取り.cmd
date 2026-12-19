@echo off
if "%~1"=="" (echo Drag a photo folder onto this file. & pause & exit /b)
set PYTHONUTF8=1
"%~dp0boot\Scripts\python.exe" "%~dp0run.py" "%~1"
pause
