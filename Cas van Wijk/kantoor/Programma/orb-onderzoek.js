// Kopje ORB, deel 2 (V27.47): de backtests, de vergelijking met de andere tactieken en het brein.
// De cijfers komen uit orb-dossier.json (ronde 108), het brein uit orb-proces.cjs op deze pc. Hier wordt niets geschat of nagebootst.
(() => {
  const { nl, usd, moment, zet, svg, tabel } = window.orbHulp;
  document.head.append(node("style", {}, `
.orb .warmte{table-layout:fixed;min-width:560px}.orb .warmte td{text-align:center;padding:6px;border:2px solid var(--card)}.orb .warmte td:first-child,.orb .warmte th:first-child{text-align:left;padding-left:0;white-space:nowrap}.orb .warmte th{text-align:center}
.orb .warmte .gekozen{outline:2px solid var(--ink);outline-offset:-2px;border-radius:4px}
.orb .oordeel{border-left:3px solid var(--lijn);padding:4px 0 4px 12px;margin:10px 0}
.orb .voortgang{display:grid;grid-template-columns:minmax(60px,1fr) auto;gap:8px;align-items:center}
.orb .team{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:10px}
.orb .team p{margin:3px 0 0;font-size:.92rem}
@media(max-width:700px){.orb .team{grid-template-columns:minmax(0,1fr)}}`));
  const komma = x => String(x).replace(".", ",");
  const doelen = [...[1, 2, 3, 5, 7.5, 10, 15, 20].map(waarde => ({ soort: "dollar", waarde })), ...[.5, 1, 1.5, 2, 3].map(waarde => ({ soort: "rr", waarde })), ...[1, 2, 3].map(waarde => ({ soort: "atr", waarde })), ...[.5, 1, 2].map(waarde => ({ soort: "range", waarde }))]
    .map(d => ({ ...d, naam: d.soort === "dollar" ? "$" + (d.waarde % 1 ? komma(d.waarde.toFixed(2)) : d.waarde) + ({ 10: " (A)", 15: " (B)", 20: " (C)" }[d.waarde] || "") : d.soort === "rr" ? "1:" + komma(d.waarde) + (d.waarde === 1 ? " (D)" : "") : komma(d.waarde) + (d.soort === "atr" ? "x ATR" : "x range") }));
  const PERIODE = ["Training 2007–2018", "Validatie 2019–2022", "Test 2023–2026", "Alle jaren", "Alle jaren, hoge kosten", "Echte ticks mei 2021–mei 2026", "Echte ticks, brede spread uit het bestand"];
  const rapport = "https://github.com/Blijemeloen/teamvanWijk/blob/main/Cas%20van%20Wijk/onderzoek/orb/RAPPORT.md";
  const keuze = { opzet: 0, doel: 9, periode: 2, soort: 0 };
  let D = null, laden = null, vakH = null, vakB = null, klok = 0, breinVorig = "", brein = null, open = new Set();
  const plus = (n, d = 2) => n == null ? "–" : (n > 0 ? "+" : "") + nl(n, d), proc = (n, d = 1) => n == null ? "–" : plus(n, d) + "%";
  const gem = a => a.length ? a.reduce((p, x) => p + x, 0) / a.length : null, naam = i => employee(i)?.name || { funded: "Eva", risk: "Amira", flow: "Yvo", gold: "Jules", tech: "CasL", trader: "Cas", manager: "Emy" }[i];
  const dossier = () => laden ||= fetch("/orb-dossier.json").then(r => { if (!r.ok) throw Error("Het onderzoeksdossier ontbreekt."); return r.json(); }).then(d => D = d).catch(e => { laden = null; throw e; });
  const rij = (soort, opzet, doel, periode) => D.varianten.find(v => v[0] === soort && v[1] === opzet && v[2] === doel && v[3] === periode)?.slice(4) || null;
  // Uitklapper die open blijft als de gegevens verversen.
  const uitklap = (sleutel, titel, ...k) => { const d = node("details", { open: open.has(sleutel) }, node("summary", {}, titel), ...k); d.addEventListener("toggle", () => d.open ? open.add(sleutel) : open.delete(sleutel)); return d; };

  // ---- Historie
  function keuzes() {
    const kies = (lijst, wat, tekst) => { const s = node("select", { onchange: () => { keuze[wat] = +s.value; vulHistorie(); } }, ...lijst.map((x, i) => option(String(i), x))); s.value = String(keuze[wat]); return field(tekst, s); };
    return node("div", { class: "rij" }, kies(D.opzet, "opzet", "Sessie"), kies(D.doel, "doel", "Winstdoel"), kies(PERIODE, "periode", "Periode"), kies(["Alleen de eerste uitbraak", "Ook een tweede instap na een stop"], "soort", "Instap"));
  }
  function jarenGrafiek(breed) {
    const R = D.jaren.find(j => j[0] === keuze.opzet && j[1] === keuze.doel), titel = "Resultaat per jaar · " + D.opzet[keuze.opzet] + ", doel " + D.doel[keuze.doel];
    if (!R) return null; const v = R.slice(2), B = Math.max(280, Math.min(1500, breed)), H = 230, L = 44, T = 14, O = 24, top = Math.max(5, ...v), dal = Math.min(-5, ...v), max = top + (top - dal) * .07, min = dal - (top - dal) * .08, y = w => T + (max - w) / (max - min) * (H - T - O), stap = (B - L) / v.length, br = Math.min(24, stap - 2);
    const G = svg("svg", { viewBox: `0 0 ${B} ${H}`, width: B, height: H, role: "img", "aria-label": titel + ". Som " + proc(v.reduce((a, x) => a + x, 0)) }), schaal = [5, 10, 20, 25, 50, 100, 200].find(s => (max - min) / s <= 6) || 500;
    for (let w = Math.ceil(min / schaal) * schaal; w <= max; w += schaal) G.append(svg("line", { x1: L, x2: B, y1: y(w), y2: y(w), class: w ? "raster" : "nul" }), svg("text", { x: L - 6, y: y(w) + 4, "text-anchor": "end" }, w + "%"));
    const tip = node("div", { class: "tip", hidden: true }), hoogst = v.indexOf(Math.max(...v)), laagst = v.indexOf(Math.min(...v));
    v.forEach((w, i) => {
      const x = L + i * stap + (stap - br) / 2, a = y(0), b = y(w), r = Math.min(4, Math.abs(b - a), br / 2), k = w >= 0 ? 1 : -1, pad = Math.abs(b - a) < .5 ? "" : `M${x} ${a}V${b + k * r}Q${x} ${b} ${x + r} ${b}H${x + br - r}Q${x + br} ${b} ${x + br} ${b + k * r}V${a}Z`;
      if (pad) G.append(svg("path", { d: pad, class: w >= 0 ? "plus" : "min" }));
      if (B > 560 || i % 2 === 0) G.append(svg("text", { x: x + br / 2, y: H - 6, "text-anchor": "middle" }, B > 760 ? D.jaar[i] : "'" + String(D.jaar[i]).slice(2)));
      if (i === hoogst || i === laagst) G.append(svg("text", { x: x + br / 2, y: b + (w >= 0 ? -4 : 14), "text-anchor": "middle", class: "label" }, plus(w, 0) + "%"));
      const vlak = svg("rect", { x: L + i * stap, y: T, width: stap, height: H - T - O, fill: "transparent" });
      vlak.addEventListener("pointerenter", () => { tip.hidden = false; tip.textContent = D.jaar[i] + ": " + proc(w); const s = G.getBoundingClientRect().width / B; tip.style.left = Math.max(0, Math.min(B * s - tip.offsetWidth, (x + br / 2) * s - tip.offsetWidth / 2)) + "px"; }); vlak.addEventListener("pointerleave", () => { tip.hidden = true; }); G.append(vlak);
    });
    return [node("h3", {}, titel), node("p", { class: "small" }, "Som van de trades bij 0,50% risico en echte kosten. " + v.filter(x => x > 0).length + " van de " + v.length + " jaren in de plus."), node("div", { class: "beeld" }, G, tip), uitklap("jaren", "Jaren als tabel", tabel(["Jaar", "Resultaat"], v.map((w, i) => [D.jaar[i], proc(w)])))];
  }
  function warmte() {
    const alle = D.doel.map((_, j) => D.opzet.map((_, o) => rij(keuze.soort, o, j, keuze.periode)?.[12] ?? null)), top = Math.max(.05, ...alle.flat().map(x => Math.abs(x ?? 0)));
    const cel = (w, o, j) => node("td", { class: o === keuze.opzet && j === keuze.doel ? "gekozen" : "", style: w == null ? null : "background:color-mix(in srgb,var(" + (w > 0 ? "--lijn" : "--min") + ") " + Math.round(Math.min(1, Math.abs(w) / top) * 45) + "%,transparent)" }, w == null ? "–" : plus(w, 2));
    return node("div", { class: "schuif" }, node("table", { class: "warmte" }, node("thead", {}, node("tr", {}, ...["Winstdoel", ...D.opzet].map(x => node("th", { scope: "col" }, x)))), node("tbody", {}, ...D.doel.map((d, j) => node("tr", {}, node("td", {}, d), ...D.opzet.map((_, o) => cel(alle[j][o], o, j)))))));
  }
  function vulHistorie() {
    const m = rij(keuze.soort, keuze.opzet, keuze.doel, keuze.periode), tegel = (n, w, x) => node("div", { class: "tegel" }, node("span", {}, n), node("strong", {}, w), node("small", {}, x)), K = D.kern.rijen[0], KORT = { 0: "Azië", 1: "Londen", 2: "New York", 3: "Beurs 09:30", 4: "Azië +60m" }[keuze.opzet];
    const R = D.risico.filter(r => r[0] === keuze.opzet && r[1] === keuze.doel), mc = D.montecarlo.rijen.filter(r => r[0] === KORT && r[1] === D.doel[keuze.doel]), wf = D.walkforward.rijen, groepen = [...new Set(wf.map(r => r[0]))], test = D.varianten.filter(v => v[0] === 0 && v[3] === 2), best = [...test].sort((a, b) => b[9] - a[9])[0];
    zet(vakH, node("h2", {}, "Historische prestaties"),
      node("div", { class: "oordeel" }, node("strong", {}, "Op goud verdient deze strategie na kosten niets."), node("p", {}, "Getest: 380 instellingen, 2007 tot en met 2026. Gemiddeld per trade " + plus(K[1], 3) + "R in 2007–2018, " + plus(K[3], 3) + "R in 2019–2022 en " + plus(K[5], 3) + "R in 2023–2026. Geen enkele instelling haalde de eisen die vooraf vaststonden. Handel hem dus niet met echt geld.")),
      keuzes(),
      m ? node("div", { class: "tegels" }, tegel("Trades", nl(m[0], 0), m[1] ? m[1] + " keer te klein lot, geen trade" : "alle uitbraken gehandeld"), tegel("Winrate", nl(m[2], 1) + "%", "langste verliesreeks " + m[13]), tegel("Nettoresultaat", proc(m[4]), usd(m[3], 0) + " op $10.000"), tegel("Gemiddeld per maand", proc(m[5], 2), "beste " + proc(m[14]) + " · slechtste " + proc(m[15])),
        tegel("Grootste terugval", nl(m[6], 1) + "%", "op de equity"), tegel("Winstfactor", nl(m[7]), "Sharpe " + nl(m[8])), tegel("Verwacht per trade", plus(m[12], 3) + "R", usd(m[11])), tegel("Gemiddelde winst", usd(m[9]), "gemiddeld verlies " + usd(m[10]))) : node("p", {}, "Deze combinatie is niet doorgerekend. De tweede instap is niet getest met de brede spread uit het tickbestand."),
      node("p", { class: "small" }, "Alles bij 0,50% risico en een start van $10.000, met spread, commissie, slippage en swap. Een lot onder 0,01 wordt niet gehandeld."),
      jarenGrafiek((vakH.clientWidth || 600) - 38),
      node("h3", {}, "Alle winstdoelen en sessies"), node("p", { class: "small" }, "Verwacht resultaat per trade in R. Blauw is winst, rood is verlies. Periode: " + PERIODE[keuze.periode] + "."), warmte(),
      node("h3", {}, "Meer uit het onderzoek"),
      uitklap("doelen", "Haalt hij jullie doelen?", tabel(["Doel", "Uitkomst"], [
        ["5% per maand", "Nee. De beste van 95 instellingen haalde in 2023–2026 gemiddeld " + proc(best[9], 2) + " per maand bij 0,50% risico (" + D.opzet[best[1]] + ", " + D.doel[best[2]] + ")."],
        ["Terugval onder 5%", "Nee. Bij 0,50% risico bleef " + (test.filter(v => v[10] < 5).length || "geen") + " van de 95 instellingen in 2023–2026 onder 5%."],
        ["Terugval onder 20%", test.filter(v => v[10] < 20).length + " van de 95 instellingen bij 0,50% risico in 2023–2026."],
        ["Geschikt voor een propfirm", "Nee. Hij haalt beide fases binnen 90 dagen in hooguit " + Math.max(...D.vergelijking.filter(x => /ORB/.test(x.naam)).map(x => x.alle)) + "% van de starts."],
        ["15% consistency rule", "Zit in de EA als instelling ConsistentiePct. Bij 15 opent hij geen nieuwe trade op een dag die al 15% van je totale winst is."]], "")),
      uitklap("risico", "Risico van 0,10% tot 1,00% voor deze keuze", tabel(["Risico", "Periode", "Netto", "Per maand", "Terugval", "Te klein lot"], R.map(r => [nl(r[2]) + "%", { 2: "2023–2026", 3: "alle jaren", 5: "echte ticks" }[r[3]], proc(r[5]), proc(r[6], 2), nl(r[7], 1) + "%", r[4]]))),
      uitklap("montecarlo", "Monte Carlo: 10.000 nagespeelde jaren", mc.length ? tabel(["Risico", "Midden", "Slechtste 5%", "Beste 5%", "Kans op winstjaar", "Kans op 5% per maand", "Terugval >5%", "Terugval >10%", "Terugval >20%"], mc.map(r => [komma(r[2]) + "%", ...r.slice(3, 6).map(x => proc(x)), ...r.slice(6).map(x => nl(x, x && x < 1 ? 2 : 0) + "%")])) : node("p", { class: "small" }, "Doorgerekend voor $10, $15, $20 en 1:1. Kies een van die doelen.")),
      uitklap("walk", "Walk-forward: elk jaar de beste van de drie jaar ervoor", tabel(["Keuze uit", "Trades", "R per trade", "Bij hoge kosten", "Jaren met winst"], groepen.map(g => { const r = wf.filter(x => x[0] === g), n = r.reduce((a, x) => a + x[4], 0); return [g, n, plus(r.reduce((a, x) => a + x[4] * x[5], 0) / n, 3), plus(r.reduce((a, x) => a + x[4] * x[6], 0) / n, 3), r.filter(x => x[7] > 0).length + " van " + r.length]; }))),
      uitklap("filters", "Filters: wat voegt elk filter toe?", node("p", { class: "small" }, "Verschil in R per trade ten opzichte van zonder filter. Geen enkel filter haalt de eisen, dus geen enkel filter zit in de EA."), tabel(["Filter", "2007–2018", "2019–2022", "2023–2026", "Resultaat test", "Trades over", "Helpt"], D.filters.rijen.map(r => [r[0], plus(r[1], 3), plus(r[4], 3), plus(r[6], 3), plus(r[10], 3) + "R", r[11] + "%", r[12]]))),
      uitklap("ticks", "Uitvoering op echte ticks", tabel(["Sessie", "Doel", "Trades", "M5", "Ticks", "1 s later", "Ticks, hoge kosten", "Ticks, brede spread"], D.uitvoering.rijen.map(r => [r[0], r[1], r[2], plus(r[3], 3), plus(r[4], 3), plus(r[5], 3), plus(r[7], 3), plus(r[10], 3)]))),
      vergelijking());
  }

  // ---- Vergelijking met de andere tactieken: vaste regels op dezelfde metingen
  const kans = x => x.kans.map(k => Math.round(k / 183 * 100));
  function oordelen() {
    const V = D.vergelijking, orb = V.filter(x => /ORB/.test(x.naam)), oud = V.filter(x => !/ORB/.test(x.naam)), hoog = [...oud].sort((a, b) => b.alle - a.alle), orbBest = [...orb].sort((a, b) => b.alle - a.alle)[0], veilig = oud.filter(x => x.kwijt.every(k => !k)), kwetsbaar = V.filter(x => x.kwijt.some(k => k >= 5));
    const F = [...D.filters.rijen].sort((a, b) => Math.min(b[1], b[4], b[6]) - Math.min(a[1], a[4], a[6]))[0], sessie = D.opzet.map((n, o) => ({ n, r: [0, 1, 2].map(p => gem(D.varianten.filter(v => v[0] === 0 && v[1] === o && v[3] === p).map(v => v[16]))) })).sort((a, b) => Math.min(...b.r) - Math.min(...a.r))[0], [echt, duur] = D.kern.rijen, rustig = [...veilig].sort((a, b) => Math.min(...b.maand) - Math.min(...a.maand))[0];
    return [["funded", "Beide fases binnen 90 dagen: " + hoog.map(x => x.naam + " " + x.alle + "%").join(", ") + ". De beste ORB-variant haalt " + orbBest.alle + "%."],
      ["risk", "Geen enkel account kwijt in een jaar funded: " + veilig.map(x => x.naam).join(" en ") + ". Wel verlies van het account: " + kwetsbaar.map(x => x.naam + " (tot " + Math.max(...x.kwijt) + "%)").join(", ") + "."],
      ["flow", "ORB is gevoelig voor kosten: gemiddeld " + plus(echt[5], 3) + "R per trade bij echte kosten en " + plus(duur[5], 3) + "R bij hoge kosten in 2023–2026."],
      ["gold", "Minst slechte sessie voor goud: " + sessie.n + ", gemiddeld " + sessie.r.map(x => plus(x, 3) + "R").join(", ") + " in de drie perioden."],
      ["tech", "Beste filter: " + F[0] + ". Het scheelt " + [F[1], F[4], F[6]].map(x => plus(x, 3) + "R").join(", ") + " per trade, maar het resultaat blijft " + plus(F[10], 3) + "R."],
      ["trader", "Voor de challenge blijft " + hoog[0].naam + " de keuze, voor funded " + rustig.naam + ". ORB alleen op een aparte demo, om te leren."]];
  }
  function feiten() {
    const V = D.vergelijking.map(x => "- " + x.naam + " (risico " + x.risico + "): beide fases binnen 90 dagen " + kans(x).join("/") + "% in 2023/2024/2025/2026, samen " + x.alle + "%. Funded " + x.maand.map(m => nl(m)).join("/") + "% per maand. Account kwijt binnen een jaar " + x.kwijt.join("/") + "%.").join("\n");
    return "Vergelijk onze nieuwe strategie TVW-ORB (opening range breakout M15 op goud) met tactiek 1.0, 1.2 en 1.3. Gebruik alleen deze metingen, met dezelfde koersen, kosten en startdagen:\n" + V + "\nTVW-ORB over 380 instellingen, R per trade na echte kosten: " + D.kern.rijen[0].filter((_, i) => i % 2).map(x => plus(x, 3)).join(", ") + " in 2007-2018, 2019-2022, 2023-2026. Geen instelling, filter of combinatie haalde de eisen vooraf.\n" + oordelen().map(([i, t]) => naam(i) + ": " + t).join("\n") + "\nVraag: waarvoor gebruiken we elke strategie, waar zit het grootste risico en wat moeten we nog onderzoeken? Noem zwakke plekken in dit bewijs. Verzin geen cijfers.";
  }
  async function vraagTeam() {
    if (["api", "artifact"].includes(engine())) { startJob("auto", feiten(), null); nav("jobs"); return; }
    await chatDesk("vraag", "manager");
    const t = document.querySelector('textarea[placeholder^="Wat wil je weten"]');
    if (t) { t.value = feiten().slice(0, 4000); toast("De cijfers staan klaar. Kies ChatGPT of Claude."); } else toast("Rond eerst je open ronde met ChatGPT of Claude af.");
  }
  function vergelijking() {
    return node("div", { id: "orb-vergelijking" }, node("h3", {}, "Vergelijking met onze andere strategieën"), node("p", { class: "small" }, "Zelfde koersen, hoge kosten en startdagen. Kans op beide challenge-fases binnen 90 dagen (183 starts per jaar) en winst per maand als je funded bent (61 starts van een jaar)."),
      tabel(["Strategie", "Risico", "90 dagen 2023", "2024", "2025", "2026", "Samen", "Funded 2023", "2024", "2025", "2026", "Account kwijt"], D.vergelijking.map(x => [x.naam, x.risico, ...kans(x).map(k => k + "%"), x.alle + "%", ...x.maand.map(m => proc(m, 2)), x.kwijt.some(k => k) ? "tot " + Math.max(...x.kwijt) + "%" : "0%"])),
      node("h3", {}, "Oordeel van het team"), node("p", { class: "small" }, "Vaste regels op de cijfers hierboven, zonder taalmodel."),
      node("div", { class: "team" }, ...oordelen().map(([i, t]) => node("div", { class: "tegel" }, node("span", {}, naam(i) + " · " + (employee(i)?.role || "")), node("p", {}, t)))),
      node("div", { class: "rij" }, node("button", { type: "button", class: "secondary", onclick: () => vraagTeam().catch(e => toast(e.message)) }, "Laat het team dit met AI vergelijken")));
  }

  // ---- Brein
  const maat = c => c?.n ? plus(c.m) + "R (" + c.n + ")" : "–";
  function vulBrein(b) {
    const t = b.toon, sleutel = JSON.stringify([b.bezig, b.fout, b.laatst, t?.at]); if (sleutel === breinVorig) return; breinVorig = sleutel;
    const knop = node("button", { type: "button", class: "secondary", disabled: b.bezig, onclick: async () => { try { const r = await tvwBridge("orb-denk", {}); toast(r.gestart ? "Het brein onderzoekt 500 nieuwe regels." : "Het brein is al bezig."); breinVorig = ""; haalBrein(); } catch (e) { toast(e.message); } } }, "Onderzoek nu 500 extra regels");
    const kop = [node("div", { class: "kop" }, node("h2", {}, "Het brein"), node("span", { class: "merk " + (b.fout ? "fout" : b.bezig ? "let" : "goed"), role: "status" }, b.bezig ? "◔ Rekent nu" : b.fout ? "! " + b.fout : t ? "● Laatste ronde " + moment(t.at) : "○ Begint binnen een halve minuut"))];
    if (!t) return zet(vakB, ...kop, node("p", {}, "Het brein leest de goudhistorie uit MT5, legt elke uitbraak vast en bedenkt en toetst daarna eigen regels."), node("div", { class: "rij" }, knop));
    const tegel = (n, w, x) => node("div", { class: "tegel" }, node("span", {}, n), node("strong", {}, w), node("small", {}, x));
    zet(vakB, ...kop, ...(t.fouten || []).map(x => node("p", { class: "let" }, "! " + x)),
      node("div", { class: "tegels" }, tegel("Uitbraken in het register", nl(t.boek.historie + t.boek.nieuw, 0), t.boek.nieuw + " nieuw sinds het onderzoek"), tegel("Eigen regels getest", nl(t.getest, 0), nl(t.vandaag, 0) + " vandaag · " + nl(b.portie, 0) + " per uur"), tegel("Goed in alle perioden", nl(t.door[2], 0), nl(t.door[0], 0) + " goed in training, " + nl(t.door[1], 0) + " ook in validatie"),
        tegel("In proef", t.proef.length + " van " + t.eis.volgen, "op nieuwe uitbraken"), tegel("Gevalideerd", String(t.gevalideerd.length), t.gevalideerd.length ? "mag de EA gebruiken" : "de EA krijgt nog geen kennis")),
      node("p", { class: "small" }, "Zo werkt het. Elke uitbraak komt een keer in het register, met alle kenmerken en 19 uitkomsten. Elk uur bedenkt het brein nieuwe regels en toetst die op de historie. Is een regel in alle drie de perioden goed, dan volgt het hem op nieuwe uitbraken. Pas na " + t.eis.keuring.join(", ") + " nieuwe uitbraken valt een oordeel. Alleen een gevalideerde regel gaat naar de EA, en die gebruikt hem pas als jij KennisVanBrein aanzet."),
      t.boek.candles ? null : node("p", { class: "let" }, "! Nog geen goudhistorie uit MT5. Start TeamVanWijk op een goudgrafiek, dan groeit het register."),
      node("div", { class: "rij" }, knop),
      node("h3", {}, "Wat weet het brein?"), ...t.vragen.map(v => uitklap("v-" + v.id, v.vraag + " " + v.zin, tabel(v.kop, v.rijen))),
      node("h3", {}, "Regels in proef"), t.proef.length ? tabel(["Regel", "2007–2018", "2019–2022", "2023 tot nu", "Nieuwe uitbraken", "Resultaat nieuw"], t.proef.map(p => [p.tekst, maat(p.training), maat(p.validatie), maat(p.test), node("div", { class: "voortgang" }, node("div", { class: "balk", role: "img", "aria-label": (p.nieuw?.n || 0) + " van " + (p.volgende || t.eis.keuring.at(-1)) }, node("i", { style: "width:" + Math.min(100, (p.nieuw?.n || 0) / (p.volgende || t.eis.keuring.at(-1)) * 100) + "%" })), node("small", {}, (p.nieuw?.n || 0) + " van " + (p.volgende || t.eis.keuring.at(-1)))), p.nieuw?.n ? plus(p.nieuw.m) + "R" : "–"]), "") : node("p", {}, "Er loopt nu geen proef."),
      node("h3", {}, "Gevalideerde regels"), t.gevalideerd.length ? tabel(["Regel", "Sinds", "Nieuwe uitbraken", "Resultaat nieuw"], t.gevalideerd.map(p => [p.tekst, datum(p.gevalideerd), p.nieuw?.n || 0, p.nieuw?.n ? plus(p.nieuw.m) + "R" : "–"]), "") : node("p", {}, "Nog geen. Er is nog niets dat zich op nieuwe uitbraken heeft bewezen."),
      t.beste ? uitklap("beste", "Sterkste regel op de training, en waarom die niet telt", node("p", {}, t.beste.tekst + ". Training " + maat(t.beste.training) + ", validatie " + maat(t.beste.validatie) + ", test " + maat(t.beste.test) + ". Kans dat dit toeval is na " + nl(t.getest, 0) + " regels: " + nl(t.beste.toeval * 100, 0) + "%.")) : null,
      uitklap("klaar", "Afgesloten proeven (" + t.klaar.length + ")", t.klaar.length ? tabel(["Regel", "Uitslag", "Nieuwe uitbraken"], t.klaar.map(k => [k.tekst, k.uitslag, maat(k.nieuw)]), "") : node("p", { class: "small" }, "Nog geen.")),
      uitklap("recent", "Laatst geteste regels", tabel(["Regel", "2007–2018", "2019–2022", "2023 tot nu", "Uitslag"], t.recent.map(r => [r.tekst, maat(r.training), maat(r.validatie), maat(r.test), r.uitslag]), "")),
      uitklap("boek", "Laatste uitbraken in het register", t.uitbraken.length ? tabel(["Dag", "Sessie", "Kant", "Vals binnen een uur", "Verst voor", "Verst tegen", "Resultaat 1:1"], t.uitbraken.map(u => [datum(u.dag), u.opzet, u.richting > 0 ? "BUY" : "SELL", u.vals ? "ja" : "nee", nl(u.mfe) + "x", nl(u.mae) + "x", plus(u.R) + "R"]), "") : node("p", { class: "small" }, "Nog geen nieuwe uitbraken na " + datum(t.boek.tot) + ".")),
      node("p", { class: "small" }, "Alles staat in de gedeelde map van MT5, in TvW\\orb: register.csv, hypothesen per jaar en brein.json. Een nieuwe versie van het kantoor gaat daarmee verder."));
  }
  const datum = d => d ? String(d).replace(/^(\d{4})(\d\d)(\d\d)$/, "$3-$2-$1") : "–";
  async function haalBrein() {
    clearTimeout(klok); let b = null;
    try { b = await tvwBridge("orb-brein", undefined, { signal: AbortSignal.timeout(8000) }); brein = b; } catch (e) { if (!vakB.firstChild) zet(vakB, node("h2", {}, "Het brein"), node("p", { class: "fout" }, "Geen contact met het kantoor: " + e.message)); }
    if (view.page !== "orb") return;
    if (b) { vulBrein(b); leer().catch(() => {}); }
    klok = setTimeout(haalBrein, document.hidden ? 60000 : b?.bezig ? 2000 : 20000);
  }

  // ---- Kennis van dit onderzoek voor het bestaande brein, zodat het team er bij vragen uit kan putten. Heeft geen invloed op trades.
  function lessen() {
    const K = D.kern.rijen, O = oordelen(), zin = Object.fromEntries((brein?.toon?.vragen || []).map(v => [v.id, v.zin])), L = [
      ["uitkomst", "TVW-ORB opening range breakout op goud: uitkomst van de backtest", "Op XAU/USD verdient de opening range breakout met twee M15-candles na kosten niets. Over 380 instellingen was het gemiddelde per trade " + [K[0][1], K[0][3], K[0][5]].map(x => plus(x, 3) + "R").join(", ") + " in 2007-2018, 2019-2022 en 2023-2026. Bij hoge kosten " + [K[1][1], K[1][3], K[1][5]].map(x => plus(x, 3) + "R").join(", ") + ". Geen instelling haalde de eisen vooraf."],
      ["vergelijking", "TVW-ORB vergeleken met tactiek 1.0, 1.2 en 1.3", O.filter(([i]) => ["funded", "risk", "trader"].includes(i)).map(([, t]) => t).join(" ")],
      ["filters", "TVW-ORB filters: trend, volatiliteit, volume, nieuws en retest", "Van de 21 onderzochte filters en beheerregels haalt er geen een de eisen. " + O.find(([i]) => i === "tech")[1] + " " + O.find(([i]) => i === "flow")[1]]];
    if (zin.sessie) L.push(["sessies", "TVW-ORB beste sessie, dag en richting op goud", [zin.sessie, zin.dag, zin.richting].join(" ")], ["valse-uitbraken", "TVW-ORB valse uitbraken en hoe ver goud doorloopt", [zin.vals, zin.door, zin.tegen].join(" ")], ["winstdoel", "TVW-ORB take-profit, rangegrootte en slechte marktomstandigheden", [zin.doel, zin.range, zin.omstandigheden].join(" ")]);
    return L.map(([a, title, passage]) => ({ url: rapport + "#" + a, title, passage, topic: "orb", label: "Opening range breakout (TVW-ORB)" }));
  }
  let geleerd = "";
  async function leer() {
    if (!tvwLocal || !storageReady) return; await dossier(); const L = lessen(), s = JSON.stringify(L); if (s === geleerd) return;
    sharedKnowledge = await officeMemory(m => { for (const x of L) { const al = m.docs.find(d => d.url === x.url); if (!al) WijkKennis.add(m, x); else if (al.passage !== x.passage.replace(/\s+/g, " ").trim().slice(0, 1600)) { al.passage = x.passage.replace(/\s+/g, " ").trim().slice(0, 1600); al.title = x.title; al.at = Date.now(); } } }); geleerd = s;
  }
  if (tvwLocal) setTimeout(function probeer() { if (!storageReady) return setTimeout(probeer, 5000); tvwBridge("orb-brein").then(b => { brein = b; }).catch(() => {}).then(leer).catch(() => {}); }, 15000);

  window.orbOnderzoek = {
    doelen, feiten: () => dossier().then(feiten), lessen: () => dossier().then(lessen),
    toon(h, b) { vakH = h; vakB = b; if (!vakH.firstChild) zet(vakH, node("h2", {}, "Historische prestaties"), node("p", {}, "Laden…")); dossier().then(vulHistorie).catch(e => zet(vakH, node("h2", {}, "Historische prestaties"), node("p", { class: "fout" }, e.message))); breinVorig = ""; haalBrein(); },
    maat() { if (D && vakH) vulHistorie(); }
  };
})();
