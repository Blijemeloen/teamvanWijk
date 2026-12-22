@echo off
setlocal
title Team van Wijk - Bijwerken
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
echo Dit haalt de nieuwste versie uit je eigen GitHub-map. Je instellingen, database en trades blijven staan.
if defined TVW_JA goto door
choice /c JN /m "Bijwerken"
if errorlevel 2 goto einde
:door
rem Vanaf hier alles op een regel: dit bestand zelf kan door de update veranderen.
"%KERN%" -m bedrijf.beheer bijwerken && "%KERN%" -m pip install --disable-pip-version-check --only-binary :all: --require-hashes -r requirements.txt && echo Klaar. Start het kantoor met START.bat. & popd & (if not defined TVW_GEEN_PAUZE pause) & exit /b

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
