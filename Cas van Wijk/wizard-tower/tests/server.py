"""Start een echte Minecraft-server voor tests en stuurt commando's via RCON."""
import os
import pathlib
import shutil
import socket
import struct
import subprocess
import time

PROJECT = pathlib.Path(__file__).resolve().parent.parent


class Server:
    def __init__(self, map_, jar, java, poort=25565, nieuw=False):
        self.map, self.jar, self.java, self.poort = pathlib.Path(map_), jar, java, poort
        if nieuw and self.map.exists():
            shutil.rmtree(self.map)
        self.map.mkdir(parents=True, exist_ok=True)
        props = (PROJECT / "server.properties").read_text()
        props = props.replace("online-mode=true", "online-mode=false")
        props += f"server-port={poort}\nenable-rcon=true\nrcon.password=test\nrcon.port={poort + 1000}\nbroadcast-rcon-to-ops=false\npause-when-empty-seconds=0\n"
        (self.map / "server.properties").write_text(props)
        (self.map / "eula.txt").write_text("eula=true\n")
        self.pak()

    def pak(self):
        d = self.map / "world" / "datapacks"
        d.mkdir(parents=True, exist_ok=True)
        shutil.copy(PROJECT / "oplevering" / "Wizard_Tower_datapack.zip", d)

    def start(self):
        env = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS")}
        self.uit = open(self.map / "uit.log", "ab")
        self.begin = self.uit.tell()
        self.p = subprocess.Popen([self.java, "-Xmx3G", "-jar", self.jar, "nogui"], cwd=self.map, stdin=subprocess.PIPE,
                                  stdout=self.uit, stderr=subprocess.STDOUT, env=env)
        for _ in range(600):
            if "RCON running" in self.log():
                break
            if self.p.poll() is not None:
                raise RuntimeError(self.log()[-3000:])
            time.sleep(.2)
        self.verbind()
        return self

    def verbind(self):
        self.s = socket.create_connection(("127.0.0.1", self.poort + 1000), timeout=120)
        self._pakket(3, "test")

    def _pakket(self, soort, tekst):
        b = tekst.encode()
        self.s.sendall(struct.pack("<iii", len(b) + 10, 7, soort) + b + b"\0\0")
        kop = self._lees(4)
        data = self._lees(struct.unpack("<i", kop)[0])
        return data[8:-2].decode("utf-8", "replace")

    def _lees(self, n):
        b = b""
        while len(b) < n:
            d = self.s.recv(n - len(b))
            if not d:
                raise ConnectionError
            b += d
        return b

    def c(self, commando):
        return self._pakket(2, commando)

    def score(self, wie, wat):
        r = self.c(f"scoreboard players get {wie} wt.{wat}")
        return int(r.split(" has ")[1].split()[0]) if " has " in r else None

    def log(self):
        with open(self.map / "uit.log", "rb") as f:
            f.seek(self.begin)
            return f.read().decode("utf-8", "replace")

    def installeer(self, tijd=120, intro=False):
        self.c("function wt:installeer")
        einde = time.time() + tijd
        while time.time() < einde:
            if "forceloaded" not in self.c("forceload query -112 -112") and self.score("#t8", "etages") \
                    and (self.score("#leegte", "sys") is None or self.score("#leegte_klaar", "sys") == 1) \
                    and self.score("#show_klaar", "sys") in (None, 1) and self.score("#steeg_klaar", "sys") in (None, 1):      # oude versies hebben geen Leegte en geen voorbeeldtoren
                self.c(f"scoreboard players set #intro_uit wt.sys {0 if intro else 1}")      # proefspelers hoeven de film niet te zien
                time.sleep(1)
                return
            time.sleep(.5)
        raise TimeoutError

    def stop(self):
        self.c("stop")
        self.p.wait(60)
