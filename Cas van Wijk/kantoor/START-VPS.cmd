@echo off
setlocal
title Team van Wijk V27.56 - Kantoor op de VPS
pushd "%~dp0" || exit /b 1
if not exist "Programma\vps.cjs" goto ontbreekt
if not exist "TeamVanWijk.mq5" goto ontbreekt
node -e "process.exit(Number(process.versions.node.split('.')[0])>=22?0:1)" >nul 2>nul
if errorlevel 1 (
 echo Installeer Node.js 22 of hoger via https://nodejs.org/
 goto einde
)
echo Team van Wijk V27.56 op een VPS
echo Houd dit venster open. Sluit het bureaublad op afstand met het kruisje. Kies nooit Afmelden.
powercfg /change standby-timeout-ac 0 >nul 2>nul
set "AUTO=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Team van Wijk VPS.cmd"
> "%AUTO%" echo @start "" /d "%~dp0." cmd /c "%~nx0"
if exist "%AUTO%" echo Het kantoor start voortaan vanzelf als je op deze VPS inlogt.
set "EXTRA="
:opnieuw
node "Programma\bridge.cjs" --open --vps %EXTRA%
if "%errorlevel%"=="3" goto einde
echo Het kantoor is gestopt. Over 15 seconden start het opnieuw. Wil je dat niet, sluit dan dit venster.
timeout /t 15 /nobreak >nul
set "EXTRA=--herstart"
goto opnieuw
:ontbreekt
echo Pak de volledige ZIP uit. Laat de map Programma naast START-VPS.cmd staan.
:einde
popd
pause
