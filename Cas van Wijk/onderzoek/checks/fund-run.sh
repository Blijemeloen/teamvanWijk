#!/bin/bash
# Start nagebootste EA + brug met een klok op vrijdag 18-12-2026 02:00:30 UTC en draai daarna een paginatest.
# Gebruik (vanuit de map onderzoek):  bash checks/fund-run.sh checks/fund-e2e4.cjs
# KLOK = ander tijdstip in milliseconden (UTC).
# TVW_PROG = map met bridge.cjs (standaard: Beste trade strategie/Geen haast altijd slagen/Programma = tactiek 1.2).
cd "$(dirname "$0")/.."
PROG=${TVW_PROG:-"$PWD/../../Beste trade strategie/Geen haast altijd slagen/Programma"}
pkill -f mock-ea-fund.cjs; pkill -f "Programma/bridge.cjs"; sleep 1
rm -rf run34 && mkdir -p run34/app run34/local
export START_REAL=$(date +%s%3N) TVW_FAKE_NOW=${KLOK:-1797559230000} TVW_SPRONG="$PWD/run34/sprong"
(APPDATA="$PWD/run34/app" nohup node -r ./checks/mock/fake-clock.cjs checks/mock/mock-ea-fund.cjs "$PWD/run34/app" > run34/mock-ea-fund.out 2>&1 &)
(APPDATA="$PWD/run34/app" LOCALAPPDATA="$PWD/run34/local" nohup node -r ./checks/mock/fake-clock.cjs -r ./checks/mock/mock-fetch.cjs "$PROG/bridge.cjs" > run34/bridge.log 2>&1 &)
sleep 6
node "$@"
