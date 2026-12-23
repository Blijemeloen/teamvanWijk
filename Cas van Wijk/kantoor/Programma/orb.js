// Kopje ORB (V27.47): Team van Wijk – Opening Range Breakout M15. Live stand, grafiek, uitleg bij de EA en trades.
// Hoort bij Team-van-Wijk.html, orb.cjs (gegevens) en orb-onderzoek.js (historie en brein). Deze pagina plaatst geen orders.
(() => {
  document.head.append(node("style", {}, `
.orb{--lijn:#338ced;--min:#eb6263;--plus:#0aac23;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;align-items:start}
.light .orb{--lijn:#257de0;--min:#ec4647;--plus:#008a17}
.orb>section{padding:18px;min-width:0}
.orb .breed{grid-column:1/-1}
.orb h2{margin:0 0 6px;font-size:1.1rem}.orb h3{margin:16px 0 4px;font-size:1rem}
.orb p{margin:6px 0;line-height:1.5}
.orb .rij{display:flex;flex-wrap:wrap;gap:10px;align-items:end;margin-top:10px}
.orb .rij .field{flex:1 1 150px;margin:0}
.orb .kop{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 16px;align-items:baseline}
.orb .goed{color:var(--green)}.orb .let{color:#e8c176}.orb .fout{color:var(--danger)}.light .orb .let{color:#865400}
.orb .merk{font-weight:700}
.orb .tegels{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:12px}
.orb .tegel{background:var(--card2);border:1px solid var(--faint);border-radius:9px;padding:10px 12px;min-width:0}
.orb .tegel span,.orb .tegel small{display:block;color:var(--muted);font-size:.82rem;overflow-wrap:anywhere}
.orb .tegel strong{display:block;font-size:1.18rem;margin:2px 0;font-variant-numeric:tabular-nums}
.orb .sessies{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:12px}
.orb .sessie{display:block;text-align:left;background:var(--card2);border:1px solid var(--border);border-radius:9px;padding:11px 12px;color:var(--ink);min-width:0}
.orb .sessie[aria-pressed=true]{border-color:var(--lijn);box-shadow:inset 0 0 0 1px var(--lijn)}
.orb .sessie strong,.orb .sessie span{display:block}.orb .sessie span{font-size:.85rem;color:var(--muted);margin-top:3px;font-variant-numeric:tabular-nums}
.orb .sessie .status{display:table;font-weight:700;font-size:.8rem;color:var(--ink);letter-spacing:.02em;margin-top:6px}
.orb .status.goed{color:var(--green)}.orb .status.fout{color:var(--danger)}.orb .status.let{color:#e8c176}.light .orb .status.let{color:#865400}
.orb dl{display:grid;grid-template-columns:minmax(120px,38%) minmax(0,1fr);margin:10px 0 0;font-size:.93rem;font-variant-numeric:tabular-nums}
.orb dt,.orb dd{margin:0;padding:7px 8px 7px 0;border-bottom:1px solid var(--faint)}.orb dt{color:var(--muted)}
.orb table{width:100%;margin-top:10px;border-collapse:collapse;font-size:.9rem;font-variant-numeric:tabular-nums}
.orb th,.orb td{padding:7px 10px 7px 0;text-align:left;vertical-align:top;border-bottom:1px solid var(--faint)}.orb th{color:var(--muted);font-weight:600}
.orb .cijfers td:not(:first-child),.orb .cijfers th:not(:first-child){text-align:right}
.orb .schuif{overflow-x:auto}
.orb .beeld{position:relative;margin-top:10px}.orb .beeld svg{display:block;max-width:100%;height:auto}
.orb .beeld text{font-size:12px;fill:var(--muted)}.orb .beeld .label{fill:var(--ink);font-weight:600;paint-order:stroke;stroke:var(--card);stroke-width:3px}
.orb .beeld .raster{stroke:var(--faint)}.orb .beeld .lont{stroke:var(--muted)}
.orb .beeld .op{fill:var(--card);stroke:var(--muted)}.orb .beeld .neer{fill:var(--muted);stroke:var(--muted)}
.orb .beeld .opening{fill:var(--lijn);opacity:.1}.orb .beeld .range{stroke:var(--lijn);stroke-width:2}
.orb .beeld .instap{stroke:var(--ink);stroke-dasharray:5 4}.orb .beeld .doel{stroke:var(--plus);stroke-width:2;stroke-dasharray:5 4}.orb .beeld .stop{stroke:var(--min);stroke-width:2;stroke-dasharray:5 4}
.orb .beeld .cursor{stroke:var(--muted);stroke-dasharray:2 3}
.orb .beeld .plus{fill:var(--lijn)}.orb .beeld .min{fill:var(--min)}.orb .beeld .nul{stroke:var(--border)}
.orb .tip{position:absolute;top:0;pointer-events:none;background:var(--card2);border:1px solid var(--border);border-radius:7px;padding:6px 9px;font-size:.82rem;white-space:nowrap;z-index:2}
.orb .balk{height:8px;border-radius:4px;background:var(--faint);overflow:hidden;min-width:70px}.orb .balk i{display:block;height:100%;background:var(--lijn);border-radius:4px}
.orb summary{cursor:pointer;padding:9px 0}.orb details{border-bottom:1px solid var(--faint)}
.orb ol{margin:8px 0;padding-left:20px;line-height:1.55}
@media(max-width:1000px){.orb{grid-template-columns:minmax(0,1fr)}.orb .breed{grid-column:auto}.orb .sessies{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.orb>section{padding:14px}.orb .sessies{grid-template-columns:minmax(0,1fr)}.orb dl{grid-template-columns:minmax(0,40%) minmax(0,1fr)}}`));
  const oudeFull = renderFull, ams = "Europe/Amsterdam", delen = {}, alleen = "Dit werkt in het kantoor op je pc. Start dat met START.cmd.";
  const nl = (n, d = 2) => n == null || !Number.isFinite(n) ? "–" : new Intl.NumberFormat("nl-NL", { minimumFractionDigits: d, maximumFractionDigits: d }).format(n);
  const usd = (n, d = 2) => n == null || !Number.isFinite(n) ? "–" : (n < 0 ? "-" : "") + "$" + nl(Math.abs(n), d);
  const uur = t => new Date(t).toLocaleTimeString("nl-NL", { timeZone: ams, hour: "2-digit", minute: "2-digit" });
  const moment = t => new Date(t).toLocaleString("nl-NL", { timeZone: ams, weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const duur = ms => { const s = Math.max(0, Math.round(ms / 1000)), u = Math.floor(s / 3600), m = Math.floor(s / 60) % 60; const t = String(s % 60).padStart(2, "0"); return u >= 24 ? Math.floor(u / 24) + " d " + u % 24 + " u" : u ? u + ":" + String(m).padStart(2, "0") + ":" + t : m + ":" + t; };
  const zet = (vak, ...k) => vak.replaceChildren(...k.flat().filter(x => x != null && x !== false));
  const NS = "http://www.w3.org/2000/svg", svg = (tag, at, ...k) => { const n = document.createElementNS(NS, tag); for (const [a, v] of Object.entries(at)) n.setAttribute(a, v); n.append(...k); return n; };
  const tabel = (kop, rijen, soort = "cijfers") => node("div", { class: "schuif" }, node("table", { class: soort }, node("thead", {}, node("tr", {}, ...kop.map(x => node("th", { scope: "col" }, x)))), node("tbody", {}, ...rijen.map(r => node("tr", {}, ...r.map(x => node("td", {}, x)))))));
  const zoneTijd = { Tokio: "Asia/Tokyo", Londen: "Europe/London", "New York": "America/New_York" }, daar = (z, t) => new Date(t).toLocaleTimeString("nl-NL", { timeZone: zoneTijd[z], hour: "2-digit", minute: "2-digit" });
  const kant = r => r > 0 ? "BUY" : "SELL";
  // Elke status krijgt een teken en een kleur; de tekst is altijd leidend.
  const teken = { "WACHTEN OP SESSIE": ["○", ""], "RANGE OPBOUWEN": ["◔", "let"], "WACHTEN OP BREAKOUT": ["◉", "let"], "BREAKOUT BEVESTIGD": ["◆", "goed"], "TRADE GEOPEND": ["●", "goed"], "TRADE GESLOTEN": ["■", ""], "TRADE AFGEWEZEN": ["✕", "fout"], "SESSIE AFGEROND": ["–", ""] };
  const UITLEG = { "WACHTEN OP SESSIE": "De sessie is nog niet open.", "RANGE OPBOUWEN": "De eerste twee M15-candles moeten eerst sluiten.", "WACHTEN OP BREAKOUT": "Nog geen candle buiten de range gesloten.", "BREAKOUT BEVESTIGD": "Een candle sloot buiten de range.", "TRADE GEOPEND": "Uitbraak bevestigd, de trade loopt.", "TRADE GESLOTEN": "De trade is gesloten.", "TRADE AFGEWEZEN": "De EA gaf geen reden door.", "SESSIE AFGEROND": "Er was geen uitbraak voor het einde van de sessie." };
  let klok = 0, tik = 0, data = null, scheef = 0, gekozen = null, getekend = "", eaVorig = "", logVorig = "", mislukt = "";
  const nu = () => Date.now() + scheef;

  // ---- Bovenaan: koers, sessie, aftellen, winstdoel en risico
  const tegel = (naam, waarde, extra, tel) => node("div", { class: "tegel" }, node("span", {}, naam), node("strong", tel ? { "data-tel": tel } : {}, waarde), node("small", {}, extra));
  function eaStand(d) {
    if (!d.ea) return ["let", "De ORB-EA draait niet. Je ziet wel de live uitbraken, maar er worden geen trades geplaatst."];
    if (!d.ea.vers) return ["let", "De ORB-EA geeft geen teken meer sinds " + moment(d.ea.tijd) + "."];
    return d.ea.handelt ? ["goed", "● De ORB-EA handelt op demo " + d.ea.rekening + "."] : ["let", "○ De ORB-EA draait, maar handelt niet: " + (d.ea.waarom || "alleen meekijken") + "."];
  }
  function nuDeel(d) {
    const actief = d.sessies.filter(s => s.actief), eerst = [...d.sessies].sort((a, b) => a.volgende - b.volgende)[0], [kleur, tekst] = eaStand(d), oud = d.koers && d.nu - d.koers.tijd > 3e5, g = d.geld, perTrade = g ? g.vermogen * d.risicoPct / 100 : null, eur = g?.valuta === "EUR" ? perTrade : d.wissel ? perTrade * d.wissel : null;
    zet(delen.nu, node("div", { class: "kop" }, node("h2", {}, "Opening Range Breakout M15 op goud"), node("span", { class: "merk " + kleur, role: "status" }, tekst)),
      !d.koers ? node("p", { class: "fout" }, "Geen goudkoers uit MT5. " + (d.mt5.reden || "Controleer de verbinding bij Controle.")) : null,
      node("div", { class: "tegels" },
        tegel("Goudkoers", d.koers ? nl(d.koers.bid) : "–", d.koers ? "laat " + nl(d.koers.ask) + " · spread " + usd(d.koers.ask - d.koers.bid) + (oud ? " · van " + moment(d.koers.tijd) : "") : "wacht op MT5"),
        tegel("Actieve sessie", actief.length ? actief.map(s => s.naam.replace(" 09:30 New York", "")).join(" en ") : "Geen", actief.length ? "tot " + uur(Math.max(...actief.map(s => s.eind))) : "alle vier dicht"),
        tegel("Volgende opening over", duur(eerst.volgende - nu()), eerst.naam + " · " + moment(eerst.volgende), "opening"),
        tegel("M15-candle sluit over", actief.length ? duur(d.slot - nu()) : "–", actief.length ? "pas dan telt een uitbraak" : "geen sessie bezig", actief.length ? "candle" : null),
        tegel("Winstdoel", d.doelNaam, d.ea?.vers && d.ea.doel ? "ingesteld in de EA" : "ingesteld op deze pagina"),
        tegel("Risico per trade", nl(d.risicoPct) + "%", perTrade ? (eur != null ? "€ " + nl(eur) : "") + (g.valuta === "EUR" ? "" : (eur != null ? " · " : "") + nl(perTrade) + " " + g.valuta) + " van " + nl(g.vermogen, 0) : "saldo onbekend")),
      ...d.verschil.map(x => node("p", { class: "let" }, "! " + x)),
      d.aantal > 1 ? node("p", { class: "let" }, "! Er draaien " + d.aantal + " ORB-EA's op verschillende rekeningen. Je ziet de nieuwste.") : null,
      node("div", { class: "sessies", role: "group", "aria-label": "Kies een sessie" }, ...d.sessies.map(s => node("button", { type: "button", class: "sessie", "aria-pressed": String(s.id === gekozen), onclick: () => { gekozen = s.id; toon(); } },
        node("strong", {}, s.naam), node("span", {}, uur(s.open) + " tot " + uur(s.eind) + " Nederlandse tijd"),
        node("span", { class: "status " + teken[s.status][1] }, teken[s.status][0] + " " + s.status),
        node("span", {}, s.trade && s.status !== "SESSIE AFGEROND" ? kant(s.richting) + " vanaf " + nl(s.trade.instap) : s.hoog != null ? "range " + nl(s.laag) + " tot " + nl(s.hoog) : nu() < s.open ? "opent " + moment(s.open) : s.reden || "eerste twee candles lopen")))));
  }

  // ---- Alles van de gekozen sessie
  const candle = k => k ? "open " + nl(k[1]) + " · hoog " + nl(k[2]) + " · laag " + nl(k[3]) + " · slot " + nl(k[4]) : "nog niet gesloten";
  const risicoTekst = (p, d) => !p.lots ? p.reden || "–" : (p.euro != null ? "€ " + nl(p.euro) + " · " : "") + (d.geld?.valuta === "EUR" ? "" : nl(p.risico) + " " + d.geld?.valuta + " · ") + nl(p.risico / d.geld.vermogen * 100) + "%";
  function planTekst(p, d) { return "instap rond " + nl(p.instap) + ", stop " + nl(p.stop) + ", doel " + nl(p.doel) + (p.lots ? ", " + nl(p.lots) + " lot, risico " + risicoTekst(p, d) : ". " + p.reden); }
  function detailDeel(d) {
    const s = d.sessies.find(x => x.id === gekozen), t = s.trade, v = [], zetten = (a, b, k) => v.push(node("dt", {}, a), node("dd", k ? { class: k } : {}, b)), n = nu();
    zetten("Status", node("span", { class: "status " + teken[s.status][1] }, teken[s.status][0] + " " + s.status));
    zetten("Opening", moment(s.open) + " · " + daar(s.zone, s.open) + " in " + s.zone);
    zetten(n < s.open ? "Opent over" : n < s.range ? "Range klaar over" : n < s.eind ? "Sessie sluit over" : "Volgende opening over", node("span", { "data-tel": "sessie" }, duur((n < s.open ? s.open : n < s.range ? s.range : n < s.eind ? s.eind : s.volgende) - n)));
    zetten("Eerste candle", candle(s.kaarsen[0])); zetten("Tweede candle", candle(s.kaarsen[1]));
    zetten("Range High", nl(s.hoog)); zetten("Range Low", nl(s.laag));
    const g = s.hoog != null ? s.hoog - s.laag : null, punt = d.contract?.punt;
    zetten("Rangegrootte", g == null ? "–" : usd(g) + " per ounce" + (punt ? " · " + nl(g / punt, 0) + " brokerpunten" : "") + (s.atr ? " · " + nl(g / s.atr, 1) + "x ATR" : ""));
    zetten("Actuele prijs", d.koers ? nl(d.koers.bid) + " bied · " + nl(d.koers.ask) + " laat" : "–");
    zetten("Afstand tot uitbraak", !s.afstand ? "–" : s.richting ? "uitbraak is er al" : "omhoog " + usd(s.afstand.boven) + " · omlaag " + usd(s.afstand.onder));
    zetten("Bevestiging", s.richting ? (s.richting > 0 ? "▲ BUY" : "▼ SELL") + " bevestigd om " + uur(s.signaal) : s.status === "WACHTEN OP BREAKOUT" ? "nog niet: er moet een M15-candle buiten de range sluiten" : "–", s.richting ? "goed" : "");
    zetten("Entry", t ? nl(t.instap) + (t.echt ? "" : " (niet gehandeld)") : "–"); zetten("Stop-loss", t ? nl(t.stop) : "–"); zetten("Take-profit", t ? nl(t.doel) + " (" + d.doelNaam + ")" : d.doelNaam);
    zetten("Risico", t ? risicoTekst(t, d) : nl(d.risicoPct) + "%"); zetten("Lotgrootte", t ? (t.lots ? nl(t.lots) + " lot" : t.reden || "–") : s.plan?.buy?.lots ? nl(s.plan.buy.lots) + " lot bij een uitbraak nu" : "–");
    if (s.plan) { if (s.plan.buy) zetten("Bij BUY nu", planTekst(s.plan.buy, d)); if (s.plan.sell) zetten("Bij SELL nu", planTekst(s.plan.sell, d)); }
    zetten("Reden", s.reden || (s.status === "SESSIE AFGEROND" && s.richting ? "De sessie is voorbij." : UITLEG[s.status]));
    zet(delen.detail, node("h2", {}, s.naam), node("dl", {}, ...v), node("p", { class: "small" }, "Bron: " + (s.bron === "ea" ? "de ORB-EA in MT5, elke seconde." : "de M15-candles uit MT5. Die komen elke minuut binnen, dus een uitbraak kan hier tot een minuut later staan.") + (d.contract ? " Lotgrootte met " + nl(d.contract.grootte, 0) + " ounce per lot en kleinste lot " + nl(d.contract.minLot) + " (" + d.contract.bron + ")." : "")));
  }

  // ---- Grafiek: M15-candles van de sessie met twee blauwe lijnen
  function grafiekDeel(d) {
    const s = d.sessies.find(x => x.id === gekozen), K = s.balken, t = s.trade, sleutel = JSON.stringify([s.id, K.at(-1), K.length, s.hoog, s.laag, t?.instap, t?.stop, t?.doel, delen.grafiek.clientWidth, state.theme]);
    if (sleutel === getekend) return; getekend = sleutel;
    const kop = node("h2", {}, "Grafiek M15 · " + s.naam);
    if (!K.length) return zet(delen.grafiek, kop, node("p", {}, nu() < s.open ? "De candles verschijnen vanaf twee uur voor de opening, " + moment(s.open) + "." : "Er zijn geen M15-candles van deze sessie ontvangen."));
    const B = Math.max(280, Math.min(900, delen.grafiek.clientWidth - 38)), H = B < 500 ? 260 : 340, R = 66, T = 12, O = 26, van = K[0][0], tot = Math.max(s.eind, K.at(-1)[0] + 9e5), lijnen = [s.hoog, s.laag, t?.instap, t?.stop, t?.doel].filter(x => x > 0);
    let laag = Math.min(...K.map(k => k[3]), ...lijnen), hoog = Math.max(...K.map(k => k[2]), ...lijnen); const lucht = (hoog - laag || 1) * .06; laag -= lucht; hoog += lucht;
    const x = q => (q - van) / (tot - van) * (B - R), y = p => T + (hoog - p) / (hoog - laag) * (H - T - O), br = Math.max(2, Math.min(9, 9e5 / (tot - van) * (B - R) - 2));
    const G = svg("svg", { viewBox: `0 0 ${B} ${H}`, width: B, height: H, role: "img", "aria-label": "M15-candles van " + s.naam + (s.hoog != null ? ", range " + nl(s.laag) + " tot " + nl(s.hoog) : "") });
    const stap = [.5, 1, 2, 5, 10, 20, 50, 100, 200].find(z => (hoog - laag) / z <= 6) || 500; for (let p = Math.ceil(laag / stap) * stap; p < hoog; p += stap) G.append(svg("line", { x1: 0, x2: B - R, y1: y(p), y2: y(p), class: "raster" }), svg("text", { x: B - R + 6, y: y(p) + 4 }, nl(p, stap < 1 ? 1 : 0)));
    for (let q = Math.ceil(van / 72e5) * 72e5; q < tot; q += 72e5) if (x(q) < B - R - 18 && x(q) > 14) G.append(svg("text", { x: x(q), y: H - 8, "text-anchor": "middle" }, uur(q)));
    G.append(svg("rect", { x: x(s.open), y: T, width: Math.max(1, x(s.range) - x(s.open)), height: H - T - O, class: "opening" }));
    for (const k of K) { const m = x(k[0] + 45e4), a = y(Math.max(k[1], k[4])), b = y(Math.min(k[1], k[4])); G.append(svg("line", { x1: m, x2: m, y1: y(k[2]), y2: y(k[3]), class: "lont" }), svg("rect", { x: m - br / 2, y: a, width: br, height: Math.max(1, b - a), class: k[4] >= k[1] ? "op" : "neer" })); }
    const merken = [], lijn = (p, klas, naam, van2) => { if (!(p > 0)) return; merken.push([y(p), naam + " " + nl(p)]); G.append(svg("line", { x1: x(van2), x2: B - R, y1: y(p), y2: y(p), class: klas })); };
    lijn(s.hoog, "range", "Range High", s.open); lijn(s.laag, "range", "Range Low", s.open);
    if (t) { lijn(t.doel, "doel", "Doel", s.signaal); lijn(t.instap, "instap", "Instap", s.signaal); if (Math.abs(t.stop - (t.richting > 0 ? s.laag : s.hoog)) > .02) lijn(t.stop, "stop", "Stop", s.signaal); }
    // Labels na de lijnen: boven of onder de eigen lijn, op een plek zonder ander label en liefst zonder andere lijn.
    const bezet = [], past = (q, streng) => q > T + 8 && q < H - O && !bezet.some(b => Math.abs(b - q) < 13) && !(streng && merken.some(([l]) => l > q - 11 && l < q + 3));
    for (const [l, tekst] of merken) { const P = [-5, 14, -19, 28, -33, 42, -47, 56].map(z => l + z), q = P.find(z => past(z, true)) ?? P.find(z => past(z)) ?? l - 5; bezet.push(q); G.append(svg("text", { x: B - R - 4, y: q, "text-anchor": "end", class: "label" }, tekst)); }
    const cursor = svg("line", { y1: T, y2: H - O, class: "cursor", visibility: "hidden" }), tip = node("div", { class: "tip", hidden: true }), vak = node("div", { class: "beeld" }, G, tip); G.append(cursor);
    G.addEventListener("pointermove", e => { const r = G.getBoundingClientRect(), q = van + (e.clientX - r.left) / r.width * B / (B - R) * (tot - van), k = K.find(z => q >= z[0] && q < z[0] + 9e5); if (!k) { tip.hidden = true; cursor.setAttribute("visibility", "hidden"); return; }
      const m = x(k[0] + 45e4); cursor.setAttribute("x1", m); cursor.setAttribute("x2", m); cursor.setAttribute("visibility", "visible"); tip.hidden = false; tip.textContent = uur(k[0]) + " · " + candle(k); tip.style.left = Math.max(0, Math.min(r.width - tip.offsetWidth, m / B * r.width - tip.offsetWidth / 2)) + "px"; });
    G.addEventListener("pointerleave", () => { tip.hidden = true; cursor.setAttribute("visibility", "hidden"); });
    zet(delen.grafiek, kop, vak, node("p", { class: "small" }, "Blauw vlak: de eerste twee candles. Blauwe lijnen: de range, die daarna vast staat. De stop ligt op de andere kant van de range. Open candle: slot hoger dan opening. Dichte candle: slot lager."),
      node("details", {}, node("summary", {}, "Candles als tabel"), tabel(["Tijd", "Open", "Hoog", "Laag", "Slot"], K.map(k => [uur(k[0]), ...k.slice(1).map(z => nl(z))]))));
  }

  // ---- De EA en de instelling van deze pagina
  function eaDeel(d) {
    const sleutel = JSON.stringify([!!d.ea, d.ea?.vers, d.ea?.handelt, d.ea?.waarom, d.keuze]); if (sleutel === eaVorig || delen.ea.contains(document.activeElement)) return; eaVorig = sleutel;
    const doel = node("select", {}, ...orbOnderzoek.doelen.map((x, i) => option(String(i), x.naam))), risico = node("select", {}, ...[.1, .25, .5, .75, 1].map(r => option(String(r), nl(r) + "%")));
    doel.value = String(orbOnderzoek.doelen.findIndex(x => x.soort === d.keuze.doel.soort && x.waarde === d.keuze.doel.waarde)); risico.value = String(d.keuze.risicoPct);
    zet(delen.ea, node("h2", {}, "De EA TVW-ORB"),
      node("p", {}, "Een aparte EA naast TeamVanWijk. Hij handelt alleen op een demo en kan niet met echt geld. Standaard kijkt hij alleen mee."),
      node("ol", {}, node("li", {}, node("a", { href: "/TVW-ORB.mq5", download: "TVW-ORB.mq5" }, "Download TVW-ORB.mq5"), " en zet hem in MT5 bij Bestand > Datamap openen > MQL5 > Experts."), node("li", {}, "Open hem in MetaEditor en druk op F7."), node("li", {}, "Open een nieuwe M15-grafiek van goud en zet hem daarop. Je ziet dan de twee blauwe lijnen en de status. Meekijken kan gewoon naast 1.3."), node("li", {}, "Wil je hem laten handelen? Doe dat op een tweede demo in een tweede MT5. Zet AlleenMeekijken op false en vul bij DemoRekening het nummer van die demo in.")),
      node("p", { class: "let" }, "! Laat hem niet handelen op de demo van 1.3. Zijn trades tellen daar mee in de daglimiet en het maximum aantal posities. Ook niet op een FTMO-challenge: MT5 noemt die ook een demo."),
      node("p", { class: "small" }, "Zelf backtesten: in MT5 bij Beeld > Strategietester. Kies TVW-ORB, XAUUSD, M15 en elke tick op basis van echte ticks. Daar handelt hij altijd, zonder echt geld. Zet MaxTerugvalPct op 20, anders stopt hij al bij 5% onder de top. De nieuwsrem werkt daar niet: MT5 heeft in de tester geen agenda."),
      node("h3", {}, "Waarmee rekent deze pagina?"),
      node("p", { class: "small" }, d.ea?.vers ? "De EA draait, dus zijn eigen instellingen gelden. Wat je hier kiest telt pas als de EA uit staat." : "Zonder EA rekent de pagina met deze keuze. Er wordt niets geplaatst."),
      node("div", { class: "rij" }, field("Winstdoel", doel), field("Risico per trade", risico), node("button", { type: "button", class: "primary", onclick: async () => {
        const k = orbOnderzoek.doelen[+doel.value]; try { await tvwBridge("orb-instellen", { doel: { soort: k.soort, waarde: k.waarde }, risicoPct: +risico.value }); toast("Bewaard."); document.activeElement?.blur(); await haal(); } catch (e) { toast(e.message); }
      } }, "Opslaan")));
  }
  function logDeel(d) {
    const l = d.log, sleutel = JSON.stringify(l); if (sleutel === logVorig) return; logVorig = sleutel;
    const R = x => x == null ? "–" : (x > 0 ? "+" : "") + nl(x) + "R", v = d.ea?.valuta || "";
    if (!l) return zet(delen.log, node("h2", {}, "Trades van de ORB-EA"), node("p", {}, "Nog geen trades. Zodra de ORB-EA draait, staat hier elke uitbraak met het besluit, de reden en het resultaat."));
    const T = l.totaal;
    zet(delen.log, node("h2", {}, "Trades van de ORB-EA"),
      node("p", {}, T.n ? T.n + (T.n === 1 ? " gesloten trade, " : " gesloten trades, ") + T.winst + " met winst · samen " + nl(T.netto) + " " + v + " · gemiddeld " + R(T.R) + (T.winstfactor ? " · winstfactor " + nl(T.winstfactor) : "") : "Nog geen gesloten trades."),
      l.sessies.length > 1 ? tabel(["Sessie", "Trades", "Winst", "Resultaat " + v, "Gemiddeld"], l.sessies.map(s => [s.naam, s.n, Math.round(s.winst / s.n * 100) + "%", nl(s.netto), R(s.R)])) : null,
      l.trades.length ? node("details", { open: l.trades.length < 6 }, node("summary", {}, "Laatste gesloten trades"), tabel(["Gesloten", "Sessie", "Kant", "Instap", "Slot", "Resultaat " + v, "In R", "Einde"], l.trades.map(x => [moment(x.uit), x.naam, x.richting ? kant(x.richting) : "–", nl(x.instap), nl(x.slot), nl(x.netto), R(x.R), { stop: "stop", doel: "doel", ea: "door de EA", hand: "met de hand" }[x.einde] || x.einde]))) : null,
      node("details", { open: true }, node("summary", {}, "Laatste besluiten van de EA"), tabel(["Tijd", "Sessie", "Uitbraak", "Besluit", "Reden"], l.besluiten.map(b => [moment(b.t), b.naam, kant(b.richting), b.besluit, b.reden]), "")));
  }

  // ---- Pagina
  function toon() {
    if (!data || view.page !== "orb") return;
    gekozen = data.sessies.some(s => s.id === gekozen) ? gekozen : (data.sessies.find(s => ["TRADE GEOPEND", "BREAKOUT BEVESTIGD", "WACHTEN OP BREAKOUT", "RANGE OPBOUWEN"].includes(s.status)) || [...data.sessies].sort((a, b) => a.volgende - b.volgende)[0]).id;
    const had = delen.nu.contains(document.activeElement) ? [...delen.nu.querySelectorAll("button")].indexOf(document.activeElement) : -1;
    nuDeel(data); if (had >= 0) delen.nu.querySelectorAll("button")[had]?.focus();
    detailDeel(data); grafiekDeel(data); eaDeel(data); logDeel(data);
  }
  async function haal() {
    try { data = await tvwBridge("orb", undefined, { signal: AbortSignal.timeout(8000) }); scheef = data.nu - Date.now(); mislukt = ""; }
    catch (e) { mislukt = e.message; }
    if (view.page !== "orb") return;
    if (mislukt) { if (!delen.nu.firstChild || data) zet(delen.nu, node("h2", {}, "Opening Range Breakout M15 op goud"), node("p", { class: "fout", role: "status" }, "Geen contact met het kantoor: " + mislukt)); return; }
    toon();
  }
  function rond() { clearTimeout(klok); if (view.page !== "orb") return; haal().finally(() => { clearTimeout(klok); if (view.page === "orb") klok = setTimeout(rond, document.hidden ? 15000 : 2000); }); }
  function tel() {
    if (view.page !== "orb" || !data || mislukt) return;
    const n = nu(), s = data.sessies.find(x => x.id === gekozen), eerst = Math.min(...data.sessies.map(x => x.volgende)), zetTel = (k, t) => { const e = delen.vak.querySelector("[data-tel=" + k + "]"); if (e) e.textContent = duur(t - n); };
    zetTel("opening", eerst); zetTel("candle", data.slot); if (s) zetTel("sessie", n < s.open ? s.open : n < s.range ? s.range : n < s.eind ? s.eind : s.volgende);
  }
  function pagina() {
    clearTimeout(klok);
    if (!delen.vak) {
      for (const k of ["nu", "detail", "grafiek", "ea", "log", "historie", "brein"]) delen[k] = node("section", { class: "panel" + (["nu", "historie", "brein"].includes(k) ? " breed" : ""), "data-deel": k });
      delen.vak = node("div", { class: "orb" }, delen.nu, delen.detail, delen.grafiek, delen.ea, delen.log, delen.historie, delen.brein);
    }
    if (delen.vak.parentNode !== id("fullview")) id("fullview").replaceChildren(delen.vak);
    getekend = "";
    if (!tvwLocal) { zet(delen.nu, node("h2", {}, "Opening Range Breakout M15 op goud"), node("p", {}, alleen)); for (const k of ["detail", "grafiek", "ea", "log", "historie", "brein"]) delen[k].hidden = true; return; }
    if (!tik) tik = setInterval(tel, 1000);
    orbOnderzoek.toon(delen.historie, delen.brein); rond();
  }
  renderFull = () => { if (view.page === "orb") { if (delen.vak?.parentNode !== id("fullview")) pagina(); } else oudeFull(); };
  Object.assign(actions, { orb: () => { nav("orb"); pagina(); } });
  window.orbHulp = { nl, usd, uur, moment, duur, zet, svg, tabel };
  let maat = 0; addEventListener("resize", () => { clearTimeout(maat); maat = setTimeout(() => { if (view.page === "orb") { getekend = ""; toon(); orbOnderzoek.maat(); } }, 300); });
})();
