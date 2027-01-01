"""Maakt oplevering/Wizard_Tower_wereld.zip: een verse wereld waarin alles al gebouwd is.

Gebruik: python3 tests/maak_wereld.py <werkmap> <server.jar> <java> [poort]
"""
import sys
import time
import zipfile

from server import PROJECT, Server

WEG = ("session.lock", "playerdata", "players", "stats", "advancements")


def main():
    s = Server(*sys.argv[1:4], int(sys.argv[4]) if len(sys.argv) > 4 else 25640, nieuw=True).start()
    s.installeer(intro=True)                 # in de echte wereld ziet iedereen de intro wel
    time.sleep(3)
    s.c("save-all flush")
    s.stop()
    wereld = s.map / "world"
    with zipfile.ZipFile(PROJECT / "oplevering" / "Wizard_Tower_wereld.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(wereld.rglob("*")):
            rel = f.relative_to(s.map)
            if f.is_file() and not any(d in WEG for d in rel.parts):
                z.write(f, rel)
        print(len(z.namelist()), "bestanden")


if __name__ == "__main__":
    main()
