// V27.59: de grafiek op je telefoon, zoals in de MetaTrader-app. Tekent de candles van MT5 met je trades erin. Doet verder niets.
// Schuiven met een vinger, groter of kleiner met twee vingers, tikken voor de cijfers van een candle.
(() => {
  "use strict";
  const NS = "http://www.w3.org/2000/svg", ams = "Europe/Amsterdam", UUR = 36e5;
  const svg = (soort, at, tekst) => { const e = document.createElementNS(NS, soort); for (const [a, v] of Object.entries(at)) e.setAttribute(a, v); if (tekst !== undefined) e.textContent = tekst; return e; };
  const getal = (n, d) => new Intl.NumberFormat("nl-NL", { minimumFractionDigits: d, maximumFractionDigits: d }).format(n);
  const klok = (t, o) => new Date(t).toLocaleString("nl-NL", { timeZone: ams, ...o });
  // Een dagcandle begint bij de broker rond middernacht, bij ons soms nog de avond ervoor. Halverwege kijken geeft altijd de goede dag.
  const dagVan = (t, tijd) => klok(tijd === "D1" ? t + 12 * UUR : t, { day: "numeric", month: "short" });
  const wanneer = (t, tijd) => tijd === "D1" ? klok(t + 12 * UUR, { weekday: "short", day: "numeric", month: "short", year: "numeric" }) : klok(t, { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  // RSI zoals MT5 hem rekent (Wilder). Alleen om te zien; het team gebruikt hem niet.
  function rsi(bars, n = 14) {
    const uit = Array(bars.length).fill(null); let op = 0, neer = 0;
    for (let i = 1; i < bars.length; i++) {
      const d = bars[i][4] - bars[i - 1][4], u = Math.max(d, 0), v = Math.max(-d, 0);
      if (i <= n) { op += u / n; neer += v / n; } else { op = (op * (n - 1) + u) / n; neer = (neer * (n - 1) + v) / n; }
      if (i >= n) uit[i] = op + neer ? 100 * op / (op + neer) : 50;
    }
    return uit;
  }
  // Ronde stappen voor de prijzen aan de zijkant.
  function stappen(laag, hoog, n) {
    const ruw = (hoog - laag) / n, m = 10 ** Math.floor(Math.log10(ruw)), s = [1, 2, 2.5, 5, 10].find(x => x * m >= ruw) * m, uit = [];
    for (let v = Math.ceil(laag / s) * s; v <= hoog; v += s) uit.push(v);
    return uit;
  }

  // vast = de grafiek van een gesloten trade: alles past in beeld en schuift niet.
  window.tvwGrafiek = function (vak, { vast = false } = {}) {
    const cijfers = document.createElement("p"), beeld = svg("svg", { role: "img", tabindex: 0 });
    cijfers.className = "cijfers"; vak.replaceChildren(cijfers, beeld);
    let d = null, stap = 8, terug = 0, kruis = null, metRsi = !vast, rsiRij = null, gepland = 0;
    const N = () => (beeld.clientWidth - d.as) / stap, klem = () => { stap = Math.min(40, Math.max(2.5, stap)); terug = Math.max(0, Math.min(terug, d.bars.length - Math.min(d.bars.length, N() * .6))); };
    const plan = () => { gepland ||= requestAnimationFrame(() => { gepland = 0; teken(); }); };

    function teken() {
      const B = beeld.clientWidth, H = beeld.clientHeight;
      if (!d || B < 80 || H < 80) return;
      const { bars, cijfers: c, tijd } = d, p = n => getal(n, c);
      d.as = Math.ceil(p(bars.at(-1)[2]).length * 6.4 + 12);
      if (vast) { stap = (B - d.as) / (bars.length + 2); terug = 0; } else klem();
      const V = B - d.as, marge = vast ? 1 : 2.5, x = i => V - (bars.length - 1 - i - terug + marge) * stap;
      const RH = metRsi && H >= 260 ? Math.min(90, Math.round(H * .2)) : 0, O = 20, onder = H - O - RH, a = Math.max(0, Math.floor(bars.length - 1 - terug + marge - V / stap)), z = Math.min(bars.length - 1, Math.ceil(bars.length - 1 - terug + marge));
      // Hoogte: de candles die je ziet. Je instap en stop komen erbij zolang de candles dan nog goed te zien zijn; bij een gesloten trade altijd.
      let laag = Infinity, hoog = -Infinity; for (let i = a; i <= z; i++) { laag = Math.min(laag, bars[i][3]); hoog = Math.max(hoog, bars[i][2]); }
      const ruimte = (hoog - laag || hoog * .001) * 1.2, midden = [laag, hoog], ver = [];
      if (vast || terug < 3) for (const l of d.lijnen.filter(l => l.soort !== "doel")) { if (vast || l.prijs >= midden[0] - ruimte && l.prijs <= midden[1] + ruimte) { laag = Math.min(laag, l.prijs); hoog = Math.max(hoog, l.prijs); } }
      const rand = (hoog - laag || hoog * .001) * .07; laag -= rand; hoog += rand;
      const y = w => 6 + (hoog - w) / (hoog - laag) * (onder - 12), in_ = w => w >= laag && w <= hoog, k = [], zet = (...e) => k.push(...e);

      // Raster, prijzen en tijden
      for (const w of stappen(laag, hoog, Math.max(3, Math.round(onder / 60)))) if (y(w) > 10 && y(w) < onder - 4) zet(svg("line", { class: "raster", x1: 0, x2: V, y1: y(w), y2: y(w) }), svg("text", { x: V + 6, y: y(w) + 4 }, p(w)));
      const om = Math.max(1, Math.ceil(74 / stap)); let vorige = "";
      for (let i = Math.ceil(a / om) * om; i <= z; i += om) {
        const t = bars[i][0], dag = dagVan(t, tijd), xx = x(i);
        if (xx < 2 || xx > V - 20) continue;
        zet(svg("line", { class: "raster", x1: xx, x2: xx, y1: 0, y2: H - O }), svg("text", { x: Math.max(xx, 22), y: H - 5, "text-anchor": "middle" }, dag === vorige && tijd !== "D1" ? klok(t, { hour: "2-digit", minute: "2-digit" }) : dag)); vorige = dag;
      }
      // Candles, in twee lijnen: omhoog en omlaag
      const w = Math.max(1, Math.min(stap * .7, stap - 1)), pad = { op: "", neer: "" };
      for (let i = a; i <= z; i++) {
        const [, o, h, l, s] = bars[i], X = x(i), b1 = y(Math.max(o, s)), b2 = Math.max(b1 + 1, y(Math.min(o, s)));
        if (X - w / 2 > V || X + w / 2 < 0) continue;
        pad[s >= o ? "op" : "neer"] += `M${(X - .5).toFixed(1)} ${y(h).toFixed(1)}h1V${y(l).toFixed(1)}h-1zM${(X - w / 2).toFixed(1)} ${b1.toFixed(1)}h${w.toFixed(1)}V${b2.toFixed(1)}h${(-w).toFixed(1)}z`;
      }
      const vlak = svg("svg", { x: 0, y: 0, width: V, height: H }); zet(vlak);
      vlak.append(svg("path", { class: "op", d: pad.op }), svg("path", { class: "neer", d: pad.neer }));
      // Trades: driehoekje bij de instap, rondje bij het sluiten, stippellijn ertussen
      const plek = t => { let i = bars.length - 1; while (i > 0 && bars[i][0] > t) i--; return i; };
      const pijl = (i, w, koop) => { const X = x(i), Y = y(w), s = koop ? 1 : -1; return svg("path", { class: "pijl " + (koop ? "koop" : "verkoop"), d: `M${X} ${Y}l-5 ${s * 9}h10z` }); };
      for (const t of d.trades) {
        if (t.van < bars[0][0] - 1 && !t.tot) continue;
        const i = plek(t.van), koop = t.kant === "LONG";
        if (t.tot) { const j = plek(t.tot); if (t.van >= bars[0][0]) vlak.append(svg("line", { class: "trade " + (t.winst >= 0 ? "winst" : "verlies"), x1: x(i), x2: x(j), y1: y(t.instap), y2: y(t.uit) })); vlak.append(svg("circle", { class: "uit " + (t.winst >= 0 ? "winst" : "verlies"), cx: x(j), cy: y(t.uit), r: 4 })); }
        if (t.van >= bars[0][0]) vlak.append(pijl(i, t.instap, koop));
      }
      // Lijnen met tekst; teksten die elkaar raken schuiven uit elkaar
      const rij = [];
      for (const l of d.lijnen) if (in_(l.prijs)) { zet(svg("line", { class: "lijn " + l.soort, x1: 0, x2: V, y1: y(l.prijs), y2: y(l.prijs) })); rij.push({ ...l, y: y(l.prijs) - 4 }); } else if (vast || terug < 3) ver.push(l);
      rij.sort((q, r) => q.y - r.y); for (let i = 0; i < rij.length; i++) rij[i].y = Math.max(i ? rij[i - 1].y + 14 : 12, rij[i].y);
      for (let i = rij.length - 1, max = onder - 4; i >= 0; i--) { rij[i].y = Math.min(rij[i].y, max); max = rij[i].y - 14; }
      for (const l of rij) zet(svg("text", { class: "naam " + l.soort, x: 6, y: l.y }, l.naam));
      // Koers van nu, rechts in een vakje
      const nu = d.bod || !vast && bars.at(-1)[4];
      if (nu && in_(nu)) zet(svg("line", { class: "nu", x1: 0, x2: V, y1: y(nu), y2: y(nu) }), svg("rect", { class: "nuvak", x: V, y: y(nu) - 9, width: d.as, height: 18, rx: 2 }), svg("text", { class: "nutekst", x: V + 6, y: y(nu) + 4 }, p(nu)));
      if (RH) {
        const Y = v => onder + 4 + (100 - v) / 100 * (RH - 8); let q = "";
        for (let i = a; i <= z; i++) if (rsiRij[i] !== null) q += (q ? "L" : "M") + x(i).toFixed(1) + " " + Y(rsiRij[i]).toFixed(1);
        zet(svg("line", { class: "scheiding", x1: 0, x2: B, y1: onder, y2: onder }));
        for (const v of [30, 70]) zet(svg("line", { class: "raster streep", x1: 0, x2: V, y1: Y(v), y2: Y(v) }), svg("text", { x: V + 6, y: Y(v) + 4 }, String(v)));
        const g = rsiRij[kruis ?? bars.length - 1]; vlak.append(svg("path", { class: "rsi", d: q })); zet(svg("text", { class: "naam", x: 6, y: onder + 14 }, "RSI(14)" + (g === null ? "" : " " + getal(g, 1))));
      }
      zet(svg("line", { class: "scheiding", x1: V, x2: V, y1: 0, y2: H - O }), svg("line", { class: "scheiding", x1: 0, x2: B, y1: H - O, y2: H - O }));
      if (kruis !== null && bars[kruis]) { const X = x(kruis); if (X >= 0 && X <= V) zet(svg("line", { class: "kruis", x1: X, x2: X, y1: 0, y2: H - O })); }
      beeld.replaceChildren(...k);
      const b = bars[kruis ?? bars.length - 1];
      cijfers.replaceChildren(...[wanneer(b[0], tijd), "O " + p(b[1]), "H " + p(b[2]), "L " + p(b[3]), "C " + p(b[4])].flatMap(t => { const e = document.createElement("span"); e.textContent = t; return [e, " "]; }));
      vak.dispatchEvent(new CustomEvent("beeld", { detail: { terug, ver } }));
    }

    // ---- Vingers ----
    const vingers = new Map(); let begin = null;
    const afstand = () => { const [a, b] = [...vingers.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
    const start = () => { const v = [...vingers.values()]; begin = v.length ? { x: v[0].x, y: v[0].y, terug, stap, ver: v.length > 1 ? afstand() : 0, op: performance.now(), los: begin?.los || v.length > 1 } : null; };
    beeld.addEventListener("pointerdown", e => { if (!d) return; vingers.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (vingers.size === 1) begin = null; try { beeld.setPointerCapture(e.pointerId); } catch {} start(); });
    beeld.addEventListener("pointermove", e => {
      if (!vingers.has(e.pointerId) || !begin) return;
      vingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (vast) { if (Math.abs(e.clientX - begin.x) > 6) { begin.los = true; wijs(e.clientX); } return; }
      if (vingers.size > 1) { stap = begin.stap * afstand() / (begin.ver || 1); return plan(); }
      if (Math.abs(e.clientX - begin.x) > 6) begin.los = true;
      if (begin.los) { terug = begin.terug + (e.clientX - begin.x) / stap; plan(); }
    });
    const op = e => { if (!vingers.delete(e.pointerId)) return; if (e.type === "pointerup" && begin && !begin.los && performance.now() - begin.op < 600) wijs(e.clientX, true); if (vingers.size) start(); else begin = null; };
    beeld.addEventListener("pointerup", op); beeld.addEventListener("pointercancel", op);
    function wijs(px, tik) {
      const V = beeld.clientWidth - d.as, i = Math.max(0, Math.min(d.bars.length - 1, Math.round(d.bars.length - 1 - terug + (vast ? 1 : 2.5) - (V - (px - beeld.getBoundingClientRect().left)) / stap)));
      kruis = tik && kruis === i ? null : i; plan();
    }
    const zoom = f => { if (!d) return; stap *= f; plan(); };
    beeld.addEventListener("wheel", e => { if (vast || !d) return; e.preventDefault(); if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { terug -= e.deltaX / stap; plan(); } else zoom(e.deltaY < 0 ? 1.15 : 1 / 1.15); }, { passive: false });
    beeld.addEventListener("keydown", e => {
      if (!d) return; const s = { ArrowLeft: 1, ArrowRight: -1 }[e.key];
      if (s && vast) kruis = Math.max(0, Math.min(d.bars.length - 1, (kruis ?? d.bars.length - 1) - s)); else if (s) terug += s * 5; else if ("+=-".includes(e.key)) return zoom(e.key === "-" ? 1 / 1.25 : 1.25); else return;
      e.preventDefault(); plan();
    });
    new ResizeObserver(plan).observe(beeld);

    return {
      // houd = zelfde markt en periode: wie terugkijkt blijft staan waar hij was, ook als er een candle bij komt.
      zet(x, houd = false) {
        if (houd && d && terug >= 3) terug += x.bars.length - d.bars.length;
        if (!houd) { kruis = null; terug = 0; }
        d = { ...x, as: d?.as || 60 }; rsiRij = rsi(x.bars); if (kruis >= x.bars.length) kruis = null;
        beeld.setAttribute("aria-label", x.naam); teken();
      },
      leeg(tekst) { d = null; beeld.replaceChildren(); cijfers.textContent = tekst; },
      naarNu() { terug = 0; kruis = null; plan(); }, zoom,
      rsi(aan) { metRsi = aan; plan(); }
    };
  };
})();
