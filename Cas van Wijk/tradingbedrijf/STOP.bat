@echo off
setlocal
title Team van Wijk - Kantoor stoppen
pushd "%~dp0"
if not exist "bedrijf\beheer.py" goto uitpakken
if "%TVW_THUIS%"=="" set "TVW_THUIS=%LOCALAPPDATA%\TeamVanWijkBedrijf"
set "KERN=%TVW_THUIS%\omgevingen\kern\Scripts\python.exe"
set "PYTHONPATH=%~dp0."
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
chcp 65001 >nul 2>nul
set "UIT=1"
if not exist "%KERN%" goto geenkern
"%KERN%" -m bedrijf.beheer stop
set "UIT=%errorlevel%"
goto einde

:uitpakken
echo Pak eerst de hele zip uit en start dit bestand uit de uitgepakte map.
goto einde
:geenkern
echo Het kantoor is nog niet geinstalleerd. Start eerst INSTALLEREN.bat.
goto einde
:einde
popd
if not defined TVW_GEEN_PAUZE pause
endlocal & exit /b %UIT%
