"""Kleine testspeler (protocol 777 = Minecraft 26.3, offline modus). Loopt echt, met bewegingspakketjes."""
import hashlib
import math
import socket
import struct
import threading
import time
import uuid
import zlib


def varint(n):
    n &= 0xFFFFFFFF
    b = b""
    while True:
        d, n = n & 127, n >> 7
        b += bytes([d | (128 if n else 0)])
        if not n:
            return b


def lees_varint(b, i=0):
    n = s = 0
    while True:
        d = b[i]
        i += 1
        n |= (d & 127) << s
        s += 7
        if d < 128:
            return n, i


def tekst(s):
    return varint(len(s.encode())) + s.encode()


class Bot:
    def __init__(self, naam, poort=25565):
        self.naam, self.fase, self.druk = naam, "login", -1
        self.gemeld, self.sprongen = None, 0
        self.pos, self.klaar, self.fout = None, threading.Event(), None
        self.slot = threading.Lock()
        self.nieuwe_wereld, self.menus = False, 0
        self.stil = False                    # zoals een echte client die door een camera kijkt: geen eigen plek sturen
        self.balk = []                       # ruwe teksten boven de werkbalk en in de chat
        self.s = socket.create_connection(("127.0.0.1", poort))
        self.s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.stuur(0, varint(777) + tekst("localhost") + struct.pack(">H", poort) + varint(2))
        h = bytearray(hashlib.md5(("OfflinePlayer:" + naam).encode()).digest())
        h[6], h[8] = h[6] & 15 | 48, h[8] & 63 | 128
        self.stuur(0, tekst(naam) + uuid.UUID(bytes=bytes(h)).bytes)
        self.leeft = True
        threading.Thread(target=self._lus, daemon=True).start()
        if not self.klaar.wait(60) or self.fout:
            raise RuntimeError(f"{naam}: {self.fout}")
        threading.Thread(target=self._adem, daemon=True).start()

    def stuur(self, id_, data=b""):
        b = varint(id_) + data
        if self.druk >= 0:
            b = varint(len(b)) + zlib.compress(b) if len(b) >= self.druk else b"\0" + b
        with self.slot:
            self.s.sendall(varint(len(b)) + b)

    def _precies(self, n):
        b = bytearray()
        while len(b) < n:
            d = self.s.recv(min(65536, n - len(b)))
            if not d:
                raise ConnectionError("verbroken")
            b += d
        return bytes(b)

    def _lus(self):
        try:
            while self.leeft:
                n = s = 0
                while True:
                    d = self._precies(1)[0]
                    n |= (d & 127) << s
                    s += 7
                    if d < 128:
                        break
                b = self._precies(n)
                if self.druk >= 0:
                    m, i = lees_varint(b)
                    b = zlib.decompress(b[i:]) if m else b[i:]
                id_, i = lees_varint(b)
                self._pakket(id_, b[i:])
        except Exception as e:
            if self.leeft:
                self.fout = self.fout or repr(e)
            self.leeft = False
            self.klaar.set()

    def _pakket(self, id_, b):
        if self.fase == "login":
            if id_ == 0:
                self.fout = b[:300]
                raise ConnectionError
            if id_ == 3:
                self.druk = lees_varint(b)[0]
            elif id_ == 2:
                self.stuur(3)
                self.fase = "config"
                self.stuur(0, tekst("nl_nl") + bytes([4]) + varint(0) + b"\1\x7f" + varint(1) + b"\0\1" + varint(0))
        elif self.fase == "config":
            if id_ == 2:
                self.fout = b[:300]
                raise ConnectionError
            if id_ == 15:
                self.stuur(7, varint(0))
            elif id_ == 4:
                self.stuur(4, b)
            elif id_ == 5:
                self.stuur(5, b)
            elif id_ == 3:
                self.stuur(3)
                self.fase = "play"
        elif id_ == 45:
            self.stuur(28, b)
        elif id_ == 62:
            self.stuur(45, b)
        elif id_ == 11:
            self.stuur(11, struct.pack(">f", 64.0))
        elif id_ == 73:
            n, i = lees_varint(b)
            x, y, z = struct.unpack_from(">ddd", b, i)
            vlag = struct.unpack_from(">i", b, i + 56)[0]
            o = self.pos or (0, 0, 0)
            self.sprongen += 1
            self.pos = tuple(v + (o[k] if vlag >> k & 1 else 0) for k, v in enumerate((x, y, z)))
            self.stuur(0, varint(n) + struct.pack(">dddff", *self.pos, 0, 0))
            if self.nieuwe_wereld or not self.klaar.is_set():
                self.nieuwe_wereld = False
                self.stuur(44)
                self.klaar.set()
        elif id_ == 84:                      # andere dimensie
            self.nieuwe_wereld = True
        elif id_ == 32:
            self.fout = b[:300]
            raise ConnectionError
        elif id_ in (89, 124, 114, 116, 143):     # ook titels en menu's
            self.menus += id_ == 143
            self.balk.append((time.time(), b))

    def _adem(self):
        n = 0
        while self.leeft:                    # net als een echte client: hoogstens een positie per tik
            n += 1
            try:
                if not self.stil and (self.pos != self.gemeld or n % 20 == 0):
                    self._meld()
                self.stuur(13)
            except OSError:
                return
            time.sleep(.05)

    def _meld(self):
        self.gemeld = self.pos
        self.stuur(30, struct.pack(">ddd", *self.gemeld) + b"\1")

    def loop(self, *doelen, stap=.28):
        """Loopt rechte stukken naar (x, z) of (x, y, z), met 20 stapjes per seconde."""
        for d in doelen:
            d = (d[0], self.pos[1], d[1]) if len(d) == 2 else d
            n = max(1, math.ceil(math.dist(self.pos, d) / stap))
            a, sprong = self.pos, self.sprongen
            for i in range(1, n + 1):
                if self.sprongen != sprong:  # de server heeft ons verplaatst: stoppen met lopen
                    return time.sleep(.2)
                self.pos = tuple(a[k] + (d[k] - a[k]) * i / n for k in range(3))
                time.sleep(.05)
        time.sleep(.2)

    def wacht_op(self, x, z, tijd=10):
        """Wacht tot een teleport van de server is aangekomen."""
        einde = time.time() + tijd
        while math.hypot(self.pos[0] - x, self.pos[2] - z) > 1:
            if time.time() > einde:
                raise TimeoutError(f"{self.naam} staat op {self.pos}")
            time.sleep(.02)
        time.sleep(.15)

    def kijk(self, yaw, pitch):
        self.stuur(32, struct.pack(">ff", yaw, pitch) + b"\0")

    def toetsen(self, vooruit=False, achteruit=False, sluip=False, links=False, rechts=False, spring=False):
        self.stuur(43, bytes([vooruit + 2 * achteruit + 4 * links + 8 * rechts + 16 * spring + 32 * sluip]))

    def tover(self, yaw=None, pitch=0.0):
        """Rechtermuisknop met wat er in de hand zit, kijkend naar (yaw, pitch)."""
        self.klikken = getattr(self, "klikken", 0) + 1
        if yaw is not None:
            self.richting = (yaw, pitch)
            self.kijk(yaw, pitch)
        self.stuur(67, varint(0) + varint(self.klikken) + struct.pack(">ff", *getattr(self, "richting", (0.0, 0.0))))

    def typ(self, commando):
        """Commando zoals een gewone speler zonder rechten het intypt."""
        self.stuur(7, tekst(commando))

    def zag(self, woord, sinds):
        return any(t >= sinds and woord.encode() in b for t, b in self.balk)

    def weg(self):
        self.leeft = False
        self.s.close()
        time.sleep(.3)
