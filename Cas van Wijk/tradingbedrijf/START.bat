@echo off
setlocal
title Team van Wijk - Kantoor starten
pushd "%~dp0"
if not exist "bedrijf\beheer.py" goto uitpakken
if "%TVW_THUIS%"=="" set "TVW_THUIS=%LOCALAPPDATA%\TeamVanWijkBedrijf"
set "KERN=%TVW_THUIS%\omgevingen\kern\Scripts\python.exe"
set "PYTHONPATH=%~dp0."
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
chcp 65001 >nul 2>nul
set "UIT=1"
if exist "%KERN%" goto start
echo Eerste keer: het kantoor wordt eerst geinstalleerd.
set "OUDE_PAUZE=%TVW_GEEN_PAUZE%"
set "TVW_GEEN_PAUZE=1"
call "%~dp0INSTALLEREN.bat"
set "TVW_GEEN_PAUZE=%OUDE_PAUZE%"
if not exist "%KERN%" goto einde
:start
"%KERN%" -m bedrijf.beheer start
set "UIT=%errorlevel%"
if not "%UIT%"=="0" goto einde
echo Dit venster mag dicht. Het kantoor blijft op de achtergrond draaien tot je STOP.bat start.
if not defined TVW_GEEN_PAUZE timeout /t 8 >nul 2>nul
popd
endlocal & exit /b 0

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
