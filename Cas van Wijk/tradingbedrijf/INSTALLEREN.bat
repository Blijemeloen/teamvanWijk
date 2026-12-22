@echo off
setlocal
title Team van Wijk - Installeren
pushd "%~dp0"
if not exist "bedrijf\beheer.py" goto uitpakken
if "%TVW_THUIS%"=="" set "TVW_THUIS=%LOCALAPPDATA%\TeamVanWijkBedrijf"
set "KERN=%TVW_THUIS%\omgevingen\kern\Scripts\python.exe"
set "PYTHONPATH=%~dp0."
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
chcp 65001 >nul 2>nul
set "UIT=1"
echo TEAM VAN WIJK - INSTALLEREN
echo.
echo Alles komt in %TVW_THUIS%
echo Er zijn geen beheerdersrechten nodig. Bij elk extra programma wordt eerst gevraagd.
echo.
if exist "%KERN%" goto pakketten
set "PY="
if defined TVW_PYTHON set "PY="%TVW_PYTHON%""
if defined PY goto maak
py -3.12-64 -c "" >nul 2>nul && set "PY=py -3.12-64"
if defined PY goto maak
py -3.13-64 -c "" >nul 2>nul && set "PY=py -3.13-64"
if defined PY goto maak
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe""
if defined PY goto maak
echo Python 3.12 (64-bit) is nodig en is niet gevonden.
where winget >nul 2>nul || goto geenpython
choice /c JN /m "Python 3.12 van python.org nu installeren via winget, alleen voor jouw account"
if errorlevel 2 goto geenpython
winget install --id Python.Python.3.12 -e --source winget --scope user
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe""
if not defined PY goto geenpython
:maak
echo Eigen omgeving maken...
%PY% -m venv "%TVW_THUIS%\omgevingen\kern"
if not exist "%KERN%" goto mislukt
:pakketten
echo Pakketten ophalen van PyPI, met controle op elk bestand. Dit duurt een paar minuten...
"%KERN%" -m pip install --disable-pip-version-check --only-binary :all: --require-hashes -r requirements.txt
if errorlevel 1 goto mislukt
"%KERN%" -m bedrijf.beheer installeer
set "UIT=%errorlevel%"
goto einde
:geenpython
echo Installeer Python 3.12 van https://www.python.org/downloads/windows/ en start dit bestand daarna opnieuw.
goto einde
:mislukt
echo Installeren is niet gelukt. Lees de melding hierboven. Meestal is er geen internet of te weinig schijfruimte.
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
