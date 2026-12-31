// De telefoonpagina van Team van Wijk (telefoon.cjs). Leest elke 10 seconden de stand en kan verder niets.
// V27.59: ingedeeld zoals de MetaTrader-app: Team, Grafiek, Handel, Geschiedenis en Berichten.
(() => {
  "use strict";
  // De sleutel staat achter het # in de link van de QR-code. Hij blijft daar staan, zodat de pagina ook vanaf je beginscherm werkt.
  // Hij wordt ook op deze telefoon bewaard, zodat een tik op een melding de juiste pagina opent.
  const uitLink = new URLSearchParams(location.hash.slice(1)).get("sleutel") || "", kluis = (x => { try { if (x) localStorage.setItem("sleutel", x); return localStorage.getItem("sleutel") || ""; } catch { return ""; } })(uitLink);
  const sleutel = uitLink || kluis, $ = q => document.querySelector(q), ams = "Europe/Amsterdam";
  const nl = (n, d = 2) => new Intl.NumberFormat("nl-NL", { minimumFractionDigits: d, maximumFractionDigits: d }).format(n);
  const tijd = t => new Date(t).toLocaleString("nl-NL", { timeZone: ams, ...(Date.now() - t > 72e6 ? { weekday: "short", day: "numeric", month: "short" } : {}), hour: "2-digit", minute: "2-digit" });
  const maak = (soort, tekst = "", klas = "") => { const e = document.createElement(soort); e.textContent = tekst; e.className = klas; return e; };
  const markt = m => /^XAU/.test(m) ? "Goud" : /^BTC/.test(m) ? "Bitcoin" : m, plus = (n, v) => (n > 0 ? "+" : "") + nl(n) + (v ? " " + v : ""), geldKleur = n => n > 0 ? "winst" : n < 0 ? "verlies" : "";
  const kant = x => x.kant === "LONG" ? "koop" : "verkoop", bewaard = (naam, x) => { try { if (x !== undefined) localStorage.setItem(naam, x); return localStorage.getItem(naam) || ""; } catch { return ""; } };
  const moment = t => new Date(t).toLocaleString("nl-NL", { timeZone: ams, day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" }).replace(",", "");
  let laatst = 0, klok = 0, bezig = false, stand = null, blad = "handel";

  function licht(soort, kop, tekst) {
    const k = $("#licht strong"); k.className = soort; k.textContent = kop; $("#licht p").textContent = tekst;
    const s = $("#staat span"); s.className = soort; s.textContent = kop; $("#licht").dataset.soort = soort; lichtAan();
  }
  // Staat alles goed, dan volstaat het woord rechtsboven. Is er iets, dan staat het op elk blad.
  const lichtAan = () => { $("#licht").hidden = $("#licht").dataset.soort === "groen" && blad !== "team"; };
  const paren = (dl, rij) => dl.replaceChildren(...rij.map(([a, b, klas]) => { const d = maak("div"); d.append(maak("dt", a), maak("dd", b, klas)); return d; }));
  function lijst(id, rij, leeg) { $(id).replaceChildren(...(rij.length ? rij : [maak("li", leeg, "zacht los")])); }
  // De regel van een trade, net als in MetaTrader: markt en grootte, van en naar, rechts de winst.
  function regel(soort, x, naar, toen) {
    const r = maak(soort, "", "rij"), a = maak("span"), b = maak("span"), kop = maak("span");
    kop.append(maak("b", x.markt + ","), " ", maak("span", kant(x) + " " + nl(x.lots), kant(x)));
    a.append(kop, maak("small", nl(x.instap, x.cijfers) + " → " + nl(naar, x.cijfers)));
    if (toen) b.append(maak("small", toen, "toen"));
    b.append(maak("strong", plus(x.winst), geldKleur(x.winst))); r.append(a, b); return r;
  }
  const uitgeklapt = new Set();
  // Openklappen moet blijven staan als de pagina ververst.
  function klap(naam, kop, ...inhoud) {
    const d = maak("details"); d.open = uitgeklapt.has(naam);
    d.addEventListener("toggle", () => d.open ? uitgeklapt.add(naam) : uitgeklapt.delete(naam));
    d.append(kop, ...inhoud); return d;
  }
  const uitleg = x => [maak("p", x.waarom || ""), ...(x.sluit ? [maak("p", x.sluit)] : []), ...(x.meer?.length ? [Object.assign(klap("m" + x.id, maak("summary", "Meer uitleg"), ...x.meer.map(t => maak("p", t))), { className: "meer" })] : [])];
  function open(x, v) {
    const c = x.cijfers, li = maak("li"), in_ = maak("div", "", "in"), dl = maak("dl"), naar = maak("button", "Bekijk de grafiek"), rij = maak("div", "", "knoppen");
    paren(dl, [["Stop", x.stop > 0 ? nl(x.stop, c) : "geen stop", x.stop > 0 ? "" : "rood"], ...(x.stop > 0 && Number.isFinite(x.bijStop) ? [["Bij de stop", plus(x.bijStop + x.rente, v), geldKleur(x.bijStop + x.rente)]] : []), ["Doel", x.doel > 0 ? nl(x.doel, c) : "geen"],
      ["Rente", nl(x.rente) + " " + v], ["Open sinds", moment(x.van)], ...(x.deel ? [["Onderdeel", x.deel]] : []), ["Nummer", x.id]]);
    naar.addEventListener("click", () => { grafiek.kies(x.markt); ga("grafiek"); }); rij.append(naar);
    in_.append(dl, ...uitleg(x), ...(x.trend && x.doel > 0 ? [maak("p", "Het doel staat expres heel ver weg. De stop schuift mee omhoog en sluit de trade.", "zacht")] : []), rij);
    li.append(klap("o" + x.id, regel("summary", x, x.koers), in_)); return li;
  }
  function waarom(w) {
    $("#waarom").hidden = !w;
    if (!w) return;
    $("#nee").textContent = w.nee; $("#nee").hidden = !w.nee;
    $("#markten").replaceChildren(...w.markten.map(m => {
      const vak = maak("div"), deel = d => { const p = maak("p"); p.append(maak("b", d.naam + ": "), d.tekst); return p; };
      vak.append(maak("h3", m.naam));
      if (m.nee) vak.append(maak("p", m.nee, "oranje"));
      vak.append(...m.delen.map(deel));
      if (m.at) vak.append(maak("small", "Gekeken om " + tijd(m.at)));
      return vak;
    }));
  }
  // ---- V27.58: loopt het zoals de test? ----
  const svg = (soort, at, ...k) => { const e = document.createElementNS("http://www.w3.org/2000/svg", soort); for (const [a, v] of Object.entries(at)) e.setAttribute(a, v); e.append(...k); return e; };
  function meter(m) {
    $("#meter").hidden = !m;
    if (!m) return;
    const k = $("#meter strong"), v = m.stand - 100; k.className = m.kleur; k.textContent = "● " + m.titel; $("#meter .uitleg").textContent = m.uitleg;
    $("#meter .zacht").textContent = "Dag " + m.dag + ": je staat " + nl(Math.abs(v)) + "% " + (v < 0 ? "onder" : "boven") + " de start. In de test stonden op deze dag 8 van de 10 starts tussen " + plus(m.laag - 100) + "% en " + plus(m.hoog - 100) + "%.";
    // Begin met een maand in beeld en schuif mee, anders zijn de eerste dagen niet te zien.
    const B = 340, H = 190, L = 30, R = 6, T = 14, O = 22, top = Math.max(m.dag, Math.min(m.laatste, Math.max(30, m.dag * 2))), band = [[0, 100, 100], ...m.lijn].filter(([n], i, a) => !i || a[i - 1][0] < top), pt = m.punten[0]?.[0] > 0 ? [[0, 100], ...m.punten] : m.punten;
    const hoog = Math.ceil(Math.max(m.doel || 105, ...pt.map(p => p[1]), ...band.map(p => p[2])) + .5), laag = Math.floor(Math.min(90, ...pt.map(p => p[1])) - .5), x = n => L + n / top * (B - L - R), y = w => T + (hoog - w) / (hoog - laag) * (H - T - O);
    const pad = rij => rij.map(([n, w], i) => (i ? "L" : "M") + x(n).toFixed(1) + " " + y(w).toFixed(1)).join(""), s = svg("svg", { viewBox: `0 0 ${B} ${H}`, role: "img", "aria-label": "Jouw rekening op dag " + m.dag + ": " + nl(m.stand) + ", start is 100. De grijze baan is waar 8 van de 10 starts in de test zaten." });
    s.append(svg("clipPath", { id: "vak" }, svg("rect", { x: L, y: 0, width: B - L - R, height: H })), svg("path", { class: "band", "clip-path": "url(#vak)", d: pad(band.map(r => [r[0], r[2]])) + pad([...band].reverse().map(r => [r[0], r[1]])).replace("M", "L") + "Z" }));
    for (const [w, naam] of [...(m.doel ? [[m.doel, "doel"]] : []), [100, "start"], [90, "grens"]]) s.append(svg("line", { x1: L, x2: B - R, y1: y(w), y2: y(w), class: w === 100 ? "as" : "grens" }), svg("text", { x: L - 5, y: y(w) + 4, "text-anchor": "end" }, String(w)), svg("text", { x: B - R, y: y(w) - 4, "text-anchor": "end" }, naam));
    for (const n of [0, Math.round(top / 2), top]) s.append(svg("text", { x: x(n), y: H - 6, "text-anchor": n === top ? "end" : n ? "middle" : "start" }, "dag " + n));
    s.append(svg("path", { class: "eigen", d: pad(pt) }), svg("circle", { class: "stip", cx: x(pt.at(-1)[0]), cy: y(pt.at(-1)[1]), r: 5 }));
    $("#meter .tekening").replaceChildren(s, maak("small", "Groene lijn: jouw rekening. Grijze baan: de test."));
  }
  // ---- V27.59: de bladen, zoals in de MetaTrader-app ----
  const NAAM = { team: "Team van Wijk", grafiek: "Grafiek", handel: "Handel", geschiedenis: "Geschiedenis", trade: "Trade", berichten: "Berichten" };
  function kop() {
    const g = stand?.geld, v = g?.valuta || "", o = $("#onder"), zet = (t, klas = "") => { o.textContent = t; o.className = klas; };
    $("#kop").textContent = NAAM[blad]; $("#terug").hidden = blad !== "trade";
    if (blad === "handel") { const n = (stand?.open || []).reduce((q, x) => q + x.winst, 0); stand?.open.length ? zet(plus(n, v), geldKleur(n)) : zet("Niets open"); }
    else if (blad === "grafiek") zet(grafiek.kop());
    else if (blad === "geschiedenis") zet("Alle markten");
    else if (blad === "trade") { const x = toen.nu(); $("#kop").textContent = x ? x.markt + ", " + kant(x) + " " + nl(x.lots) : NAAM.trade; x ? zet(plus(x.winst, v), geldKleur(x.winst)) : zet(""); }
    else if (blad === "team") zet(stand?.team?.tactiek || "Geen tactiek");
    else zet("Van het team");
  }
  function ga(naar) {
    const nieuw = naar !== blad; blad = naar;
    for (const d of document.querySelectorAll("[data-blad]")) d.hidden = d.dataset.blad !== naar;
    for (const k of document.querySelectorAll("[data-naar]")) k.dataset.naar === (naar === "trade" ? "geschiedenis" : naar) ? k.setAttribute("aria-current", "page") : k.removeAttribute("aria-current");
    if (naar !== "trade") bewaard("blad", naar);
    lichtAan(); kop(); if (nieuw) scrollTo(0, 0);
    if (naar === "grafiek") grafiek.haal(); if (naar === "geschiedenis") boek.haal();
  }
  async function lees(weg) {
    const r = await fetch(weg, { headers: { Authorization: "Bearer " + sleutel }, cache: "no-store", signal: AbortSignal.timeout(12000) });
    if (!r.ok) throw Object.assign(Error(r.status === 404 ? await r.text() : "Nu geen verbinding met het kantoor."), { code: r.status });
    return r.json();
  }
  const kies = (vak, rij, nu, doe) => $(vak).replaceChildren(...rij.map(([w, naam]) => { const k = maak("button", naam); k.dataset.kies = w; k.setAttribute("aria-pressed", w === nu); k.addEventListener("click", () => doe(w)); return k; }));

  // De grafiek van nu. Eerst alle candles, daarna elke 3 seconden alleen de laatste.
  const grafiek = (() => {
    const plaat = tvwGrafiek($("#nu")), TIJD = ["M15", "H1", "H4", "D1"];
    let m = bewaard("markt"), tijd = TIJD.includes(bewaard("tijd")) ? bewaard("tijd") : "H1", d = null, wek = 0, beurt = 0, merk = "", vol = 0;
    const open = () => blad === "grafiek" && !document.hidden;
    function lijnen() {
      const v = stand?.geld?.valuta || "", p = n => nl(n, d.cijfers), uit = d.open.map(x => ({ soort: kant(x), prijs: x.instap, naam: kant(x) + " " + nl(x.lots) + ", " + plus(x.winst, v) }));
      for (const [veld, soort] of [["stop", "stop"], ["doel", "doel"]]) for (const w of new Set(d.open.map(x => x[veld]).filter(q => q > 0))) { const n = d.open.filter(x => x[veld] === w).length; uit.push({ soort, prijs: w, naam: soort + " " + p(w) + (n > 1 ? " (" + n + " trades)" : "") }); }
      if (d.koopt) uit.push({ soort: "koopt", prijs: d.koopt, naam: "koopt bij " + p(d.koopt) });
      return uit;
    }
    function teken(houd) {
      if (!d.bars.length) { plaat.leeg("Nog geen koersen van MetaTrader voor deze periode."); return kop(); }
      plaat.zet({ ...d, lijnen: lijnen(), trades: [...d.dicht, ...d.open], naam: "Grafiek van " + markt(d.markt) + ", nu " + nl(d.bod || d.bars.at(-1)[4], d.cijfers) + (d.open.length ? ", " + d.open.length + " open" : ", niets open") }, houd); kop();
    }
    function knoppen() {
      const alle = stand?.grafiek || []; if (!alle.includes(m)) m = stand?.open.find(x => alle.includes(x.markt))?.markt || alle[0] || "";
      const nu = JSON.stringify([alle, m, tijd]); if ($("#markt").dataset.nu === nu) return;
      $("#markt").dataset.nu = nu; kies("#markt", alle.map(x => [x, markt(x)]), m, w => kiesNu(w, tijd)); kies("#periode", TIJD.map(x => [x, x]), tijd, w => kiesNu(m, w));
    }
    function kiesNu(a, b) { if (a === m && b === tijd && d) return; m = a; tijd = b; bewaard("markt", m); bewaard("tijd", tijd); d = null; knoppen(); haal(); }
    async function haal() {
      clearTimeout(wek); knoppen();
      if (!open() || !stand) return;
      const ik = ++beurt;
      if (!m) { plaat.leeg("Nog geen koersen van MetaTrader."); return; }
      if (!d) plaat.leeg("Laden…");
      try {
        // Alles opnieuw bij een andere markt, een nieuwe gesloten trade, of als de telefoon even weg was.
        const heel = !d || merk !== stand.boek || Date.now() - vol > 6e5, was = stand.boek, x = await lees("/grafiek?markt=" + m + "&tijd=" + tijd + (heel ? "" : "&n=3"));
        if (ik !== beurt) return;
        const gat = !heel && x.bars.length && x.bars[0][0] > d.bars.at(-1)[0];
        if (heel || gat) { const houd = !!d; if (gat) { vol = 0; } else { d = x; merk = was; vol = Date.now(); teken(houd); } }
        else { const eerst = x.bars[0]?.[0] ?? Infinity; d = { ...x, dicht: d.dicht, bars: [...d.bars.filter(b => b[0] < eerst), ...x.bars] }; teken(true); }
      } catch (e) { if (ik === beurt && !d) plaat.leeg(e.message); }
      if (ik === beurt && open()) wek = setTimeout(haal, 3000);
    }
    $("#nu").addEventListener("beeld", e => { $("#naarnu").disabled = e.detail.terug < 1; const t = e.detail.ver.map(l => l.naam).join(" · "); $("#buiten").textContent = "Buiten beeld: " + t; $("#buiten").hidden = !t; });
    $("#kleiner").addEventListener("click", () => plaat.zoom(1 / 1.3)); $("#groter").addEventListener("click", () => plaat.zoom(1.3)); $("#naarnu").addEventListener("click", () => plaat.naarNu());
    const rsi = aan => { $("#rsi").setAttribute("aria-pressed", aan); plaat.rsi(aan); }; rsi(bewaard("rsi") !== "uit"); $("#rsi").addEventListener("click", () => { const aan = $("#rsi").getAttribute("aria-pressed") !== "true"; bewaard("rsi", aan ? "aan" : "uit"); rsi(aan); });
    return { haal, knoppen, kies: w => kiesNu(w, tijd), kop: () => m ? m + ", " + tijd + (d?.bars.length ? " · " + nl(d.bod || d.bars.at(-1)[4], d.cijfers) : "") : "" };
  })();

  // De geschiedenis: alle gesloten trades die het kantoor kent, met erboven de som.
  const boek = (() => {
    const SINDS = [["1", "Vandaag"], ["7", "7 dagen"], ["30", "30 dagen"], ["0", "Alles"]]; let alles = null, merk = "", sinds = "0", druk = false;
    const dagVan = t => new Date(t).toLocaleDateString("sv-SE", { timeZone: ams });
    const rij = () => (alles || []).filter(x => sinds === "0" || (sinds === "1" ? dagVan(x.tot) === dagVan(Date.now()) : x.tot > Date.now() - sinds * 864e5));
    function teken() {
      const r = rij(), v = stand?.geld?.valuta || "", som = r.reduce((q, x) => q + x.winst, 0), goed = r.filter(x => x.winst > 0).length;
      kies("#sinds", SINDS, sinds, w => { sinds = w; teken(); });
      paren($("#som"), [["Winst na kosten", plus(som, v), geldKleur(som)], ["Trades", String(r.length)], ["Met winst", r.length ? goed + " (" + Math.round(goed / r.length * 100) + "%)" : "0"], ...(stand?.geld ? [["Balans", nl(stand.geld.saldo) + " " + v]] : [])]);
      lijst("#dicht", r.map(x => { const li = maak("li", "", { "Stop-loss": "stop", "Take-profit": "doel" }[x.door] || ""), k = regel("button", x, x.uit, moment(x.tot)); k.addEventListener("click", () => toen.open(x.id)); li.append(k); return li; }), sinds === "0" ? "Lege geschiedenis. Hier komt elke trade die gesloten is." : "In deze tijd is niets gesloten.");
    }
    async function haal() {
      if (druk || !stand || alles && merk === stand.boek) return;
      druk = true; const was = stand.boek;
      try { alles = await lees("/geschiedenis"); merk = was; teken(); } catch (e) { if (!alles) lijst("#dicht", [], e.message); }
      druk = false;
    }
    return { haal, rij };
  })();

  // Een gesloten trade met de grafiek van toen.
  const toen = (() => {
    const plaat = tvwGrafiek($("#toen"), { vast: true }); let id = "", x = null;
    const buur = n => { const r = boek.rij(), i = r.findIndex(q => q.id === id); return i < 0 ? null : r[i + n]; };
    const duur = ms => { const m = Math.max(1, Math.round(ms / 6e4)), d = Math.floor(m / 1440), u = Math.floor(m / 60) % 24; return d ? d + (d === 1 ? " dag " : " dagen ") + u + " uur" : u ? u + " uur " + m % 60 + " min" : m + " min"; };
    async function open(nieuw) {
      if (blad !== "trade") history.pushState({ trade: true }, "");
      id = nieuw; x = boek.rij().find(q => q.id === id) || null; ga("trade"); scrollTo(0, 0);
      $("#ouder").disabled = !buur(1); $("#nieuwer").disabled = !buur(-1); plaat.leeg("Laden…"); $("#feiten").replaceChildren(); $("#uitleg").replaceChildren();
      try {
        const r = await lees("/trade?id=" + id); if (id !== nieuw) return;
        x = r; const v = stand?.geld?.valuta || "", p = n => nl(n, x.cijfers); kop();
        paren($("#feiten"), [["Geopend", moment(x.van)], ["Gesloten", moment(x.tot)], ["Duur", duur(x.tot - x.van)], ["In", p(x.instap)], ["Uit", p(x.uit)], ...(x.stop > 0 ? [["Eerste stop", p(x.stop)]] : []), ["Winst na kosten", plus(x.winst, v), geldKleur(x.winst)], ...(x.deel ? [["Onderdeel", x.deel]] : []), ["Nummer", x.id], ...(x.bars.length ? [["Grafiek", "candles van " + { M15: "15 minuten", H1: "1 uur", H4: "4 uur", D1: "1 dag" }[x.tijd]]] : [])]);
        $("#uitleg").replaceChildren(...uitleg(x));
        if (!x.bars.length) return plaat.leeg("MetaTrader geeft geen koersen meer van toen.");
        plaat.zet({ ...x, bod: null, trades: [x], lijnen: [{ soort: kant(x), prijs: x.instap, naam: kant(x) + " " + nl(x.lots) + " op " + p(x.instap) }, { soort: "uit", prijs: x.uit, naam: "gesloten op " + p(x.uit) }, ...(x.stop > 0 && Math.abs(x.stop - x.uit) > Math.abs(x.stop - x.instap) * .1 ? [{ soort: "stop", prijs: x.stop, naam: "eerste stop " + p(x.stop) }] : [])],
          naam: "Grafiek van " + markt(x.markt) + " van " + moment(x.van) + " tot " + moment(x.tot) + ", " + plus(x.winst, v) });
      } catch (e) { if (id === nieuw) plaat.leeg(e.message); }
    }
    $("#ouder").addEventListener("click", () => { const b = buur(1); if (b) open(b.id); }); $("#nieuwer").addEventListener("click", () => { const b = buur(-1); if (b) open(b.id); });
    return { open, nu: () => x };
  })();
  $("#terug").addEventListener("click", () => history.back()); addEventListener("popstate", () => { if (blad === "trade") ga("geschiedenis"); });
  $("#staat").addEventListener("click", () => { if (stand) ga("team"); });
  for (const k of document.querySelectorAll("[data-naar]")) k.addEventListener("click", () => ga(k.dataset.naar));

  function toon(s) {
    laatst = Date.now(); const eerst = !stand; stand = s;
    $("#inhoud").hidden = $("nav").hidden = false; $("#tijd").textContent = tijd(s.nu);
    licht(s.kleur, { groen: "● Alles werkt", oranje: "● Werkt, met een let op", rood: "● Er is iets mis" }[s.kleur],
      s.redenen.join(" ") || (s.altijd ? "Loopt 24/7 door. " : "") + "Het team keek om " + tijd(s.gekeken) + " voor het laatst.");
    const g = s.geld, v = g?.valuta || "", som = s.open.reduce((q, x) => q + x.winst, 0), stops = s.open.length && s.open.every(x => x.stop > 0 && Number.isFinite(x.bijStop)) ? s.open.reduce((q, x) => q + x.bijStop + x.rente, 0) : null;
    $("#geld").hidden = !g;
    if (g) paren($("#geld dl"), [["Balans", nl(g.saldo) + " " + v], ["Equity", nl(g.vermogen) + " " + v], ...(g.vandaag === null ? [] : [["Vandaag", plus(g.vandaag, v), geldKleur(g.vandaag)]]), ...(stops === null ? [] : [["Als alle stops raken", plus(stops, v), geldKleur(stops)]]), ...(g.vers ? [] : [["Gemeten", tijd(g.at)]]), ["Rekening", s.soort || "onbekend"]]);
    const pil = $("[data-naar=handel] span"); pil.textContent = s.open.length ? plus(som) : "Handel"; pil.className = s.open.length ? "pil " + geldKleur(som) : ""; pil.parentNode.setAttribute("aria-label", s.open.length ? "Handel, open " + plus(som, v) : "Handel");
    const t = s.team;
    $("#team").hidden = !t;
    if (t) {
      $("#team h2").textContent = (t.tactiek || "Geen tactiek") + (t.fase ? " · " + t.fase : "");
      $("#team p").textContent = t.uitleg; $("#team p").hidden = !t.uitleg;
      paren($("#team dl"), [...t.regels.filter(r => !["Vermogen nu", "Vandaag"].includes(r[0])), ...(s.stil === null ? [] : [["Stilstand in 24 uur", s.stil ? s.stil + " min" : "geen"]])]);
    }
    meter(s.meter); dagAan = s.dagbericht !== false; dagknop();
    waarom(t?.waarom);
    lijst("#open", s.open.map(x => open(x, v)), "Er staat nu niets open. Dat is normaal, vaak is er urenlang niets.");
    lijst("#meldingen", (t?.meldingen || []).map(m => { const li = maak("li", m.tekst + (m.n > 1 ? " (" + m.n + "×)" : ""), "los"); li.prepend(maak("small", tijd(m.at) + " "), document.createElement("br")); return li; }), "Nog geen meldingen.");
    grafiek.knoppen(); if (eerst) ga(["team", "grafiek", "geschiedenis", "berichten"].includes(bewaard("blad")) ? bewaard("blad") : "handel"); else { kop(); if (blad === "geschiedenis") boek.haal(); }
  }
  // ---- V27.57: melding bij elke trade ----
  let dienst = null, mijn = null, publiek = "", druk = false, dagAan = true;
  const dagknop = () => { $("#dag").textContent = dagAan ? "Dagbericht uitzetten" : "Dagbericht aanzetten"; };
  const kan = "serviceWorker" in navigator && "PushManager" in window && "Notification" in window, iphone = /iPhone|iPad|iPod/.test(navigator.userAgent) || navigator.maxTouchPoints > 1 && /Macintosh/.test(navigator.userAgent);
  const uit64 = t => Uint8Array.from(atob(t.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0)), in64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  function meldvak(tekst = "", fout = false) {
    const p = $("#melding p"), blok = kan && Notification.permission === "denied", staat = !!mijn && !blok;
    $("#melding").hidden = false; p.className = fout || blok ? "rood" : "zacht";
    p.textContent = tekst || (!window.isSecureContext ? "Wil je een melding bij elke trade? Klik in het kantoor bij Controle > Team op je telefoon op Meldingen mogelijk maken en scan daarna de nieuwe code." :
      !kan ? iphone ? "Zet deze pagina eerst op je beginscherm: tik op Delen en dan op Zet op beginscherm. Open hem daarna via het nieuwe icoon." : "Deze browser kan geen meldingen tonen. Open de link in Chrome." :
      blok ? "Meldingen zijn geblokkeerd. Zet ze bij de instellingen van je telefoon aan voor deze pagina." :
      staat ? "Staat aan. Je krijgt een melding bij elke trade en als het team langer dan 10 minuten stilstaat" + (dagAan ? ", en elke dag om 20.00 uur een kort dagbericht." : ".") : "Krijg een melding bij elke trade en als het team stilstaat.");
    $("#aan").hidden = !window.isSecureContext || !kan || blok || staat; $("#proef").hidden = $("#uit").hidden = $("#dag").hidden = !staat; dagknop();
    for (const k of document.querySelectorAll("#melding button")) k.disabled = druk;
  }
  async function vraag(wat, a, meer = {}) {
    const r = await fetch("/melding", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + sleutel }, signal: AbortSignal.timeout(80000),
      body: JSON.stringify({ wat, endpoint: a.endpoint, ...meer, ...(wat === "aan" ? { p256dh: in64(a.getKey("p256dh")), auth: in64(a.getKey("auth")) } : {}) }) });
    if (!r.ok) throw Error(r.status < 500 ? await r.text() : "Er ging iets mis in het kantoor. Probeer het opnieuw.");
  }
  async function bereid(p) {
    if (publiek || !p) return;
    publiek = p;
    try {
      if (window.isSecureContext && kan) {
        dienst = await navigator.serviceWorker.register("/telefoon-sw.js"); await navigator.serviceWorker.ready;
        const a = await dienst.pushManager.getSubscription();
        // Hoort de oude aanmelding bij een ander kantoor, dan opnieuw beginnen. Anders zorgt dit dat het kantoor hem nog kent.
        if (a && a.options.applicationServerKey && in64(a.options.applicationServerKey) !== p) await a.unsubscribe(); else if (a) { await vraag("aan", a); mijn = a; }
      }
      meldvak();
    } catch (e) { publiek = ""; meldvak("Meldingen klaarzetten lukte niet: " + e.message, true); }
  }
  const knop = (id, werk) => $(id).addEventListener("click", async () => {
    if (druk) return;
    druk = true; meldvak("Even geduld…"); let t = "", fout = false;
    try { t = await werk() || ""; } catch (e) { t = e.message; fout = true; }
    druk = false; meldvak(t, fout);
  });
  knop("#aan", async () => {
    // Eerst toestemming vragen: dat mag alleen direct na je tik.
    if (await Notification.requestPermission() !== "granted") return "";
    if (!dienst) throw Error("De pagina is nog niet klaar. Probeer het over een paar tellen opnieuw.");
    const a = await dienst.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: uit64(publiek) });
    await vraag("aan", a); mijn = a;
    return "Staat aan. Tik op Stuur een proef om het te testen.";
  });
  knop("#proef", async () => { await vraag("proef", mijn); return "De proef is verstuurd. Je ziet hem binnen een paar tellen."; });
  knop("#dag", async () => { const aan = !dagAan; await vraag("dag", mijn, { aan }); dagAan = aan; });
  knop("#uit", async () => { await vraag("uit", mijn); await mijn.unsubscribe(); mijn = null; return "Meldingen staan uit."; });

  async function haal() {
    if (bezig) return;
    bezig = true; clearTimeout(klok);
    try {
      const r = await fetch("/stand", { headers: { Authorization: "Bearer " + sleutel }, cache: "no-store", signal: AbortSignal.timeout(12000) });
      if (r.status === 401) { $("#inhoud").hidden = $("nav").hidden = true; licht("rood", "● Geen toegang", "Open in het kantoor Controle > Team op je telefoon en scan de QR-code opnieuw."); return; }
      if (!r.ok) throw Error();
      const s = await r.json(); toon(s); bereid(s.melding);
    } catch {
      licht("rood", "● Geen verbinding met het kantoor", (laatst ? "Wat hieronder staat is van " + tijd(laatst) + ". " : "") + "Kijk eerst of Tailscale op je telefoon aan staat. Staat die aan, dan is je VPS of het kantoor uit.");
    } finally { bezig = false; klok = setTimeout(haal, document.hidden ? 60000 : 10000); }
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden) { haal(); grafiek.haal(); } });
  addEventListener("hashchange", () => location.reload());
  haal();
})();
