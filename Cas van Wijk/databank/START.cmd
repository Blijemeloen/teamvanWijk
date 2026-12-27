@echo off
setlocal
title Databank
pushd "%~dp0" || exit /b 1
if not exist "Programma\server.cjs" goto ontbreekt
node -e "process.exit(Number(process.versions.node.split('.')[0])>=22?0:1)" >nul 2>nul
if errorlevel 1 (
 echo Installeer Node.js 22 of hoger via https://nodejs.org/
 goto einde
)
echo De databank start en opent in je browser.
echo Houd dit venster open. Dit programma plaatst nooit orders.
node "Programma\server.cjs" --open
goto einde
:ontbreekt
echo Download de volledige map. Laat de map Programma naast START.cmd staan.
:einde
popd
pause
