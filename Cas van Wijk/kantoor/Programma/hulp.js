// Kopje Controle met demo-meter, noodstop, nieuwsagenda en controle. Hoort bij Team-van-Wijk.html en hulp.cjs.
(() => {
  document.head.append(node("style", {}, `
.noodstop{min-height:40px;padding:0 13px;border-radius:7px;font-size:.86rem;font-weight:720;background:#a3242b;color:#fff;border:1px solid #d5484f;white-space:nowrap}
.noodstop:hover{background:#bd2c34}
.noodstop[hidden],.noodbalk[hidden]{display:none}
.noodbalk{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;justify-content:center;padding:10px 16px;background:#7e1a20;color:#fff;font-size:15px}
.noodbalk button{min-height:36px;padding:0 13px;border-radius:7px;border:1px solid #ffffff80;color:#fff;background:transparent;font-weight:650}
.hulp{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;align-items:start}
.hulp>section{padding:18px;min-width:0}
.hulp h2{margin:0 0 6px;font-size:1.1rem}
.hulp h3{margin:14px 0 4px;font-size:1.25rem}
.hulp p{margin:6px 0;line-height:1.5}
.hulp .rij{display:flex;flex-wrap:wrap;gap:10px;align-items:end;margin-top:10px}
.hulp .rij .field{flex:1 1 130px;margin:0}
.hulp .breed{grid-column:1/-1}
.hulp table{width:100%;margin-top:10px;border-collapse:collapse;font-size:.9rem;font-variant-numeric:tabular-nums}
.hulp th,.hulp td{padding:8px 8px 8px 0;text-align:left;vertical-align:top;border-bottom:1px solid var(--faint)}
.hulp th{color:var(--muted);font-weight:600}
.hulp .merk{display:inline-block;min-width:66px;font-weight:700;white-space:nowrap}
.hulp .goed{color:var(--green)}.hulp .let{color:#e8c176}.hulp .fout{color:var(--danger)}
.light .hulp .let{color:#865400}
.hulp .doe{display:block;color:var(--muted)}
.hulp .meter{position:relative}
.hulp .meter svg{display:block;max-width:100%;height:auto}
.hulp .meter text{font-size:12px;fill:var(--muted)}
.hulp .meter .eigen{stroke:var(--green);stroke-width:2;fill:none}
.hulp .meter .stip{fill:var(--green);stroke:var(--card);stroke-width:2}
.hulp .meter .band{fill:var(--muted);opacity:.2}
.hulp .meter .as{stroke:var(--border)}
.hulp .meter .grens{stroke:var(--muted);stroke-dasharray:4 4}
.hulp .uitleg{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:.85rem;color:var(--muted)}
.hulp .uitleg i{display:inline-block;width:18px;height:10px;margin-right:6px;background:var(--muted);opacity:.35;border-radius:2px}
.hulp .uitleg i.l{height:2px;background:var(--green);opacity:1;vertical-align:middle}
.hulp .tip{position:absolute;top:0;pointer-events:none;background:var(--card2);border:1px solid var(--border);border-radius:7px;padding:6px 9px;font-size:.82rem;white-space:nowrap}
@media(max-width:900px){.hulp{grid-template-columns:minmax(0,1fr)}.hulp .breed{grid-column:auto}}
@media(max-width:660px){.noodstop{padding:0 11px}}`));
  const oudeFull = renderFull, ams = "Europe/Amsterdam";
  const nl = (n, d = 1) => new Intl.NumberFormat("nl-NL", { minimumFractionDigits: d, maximumFractionDigits: d }).format(n);
  const tijd = (t, o) => new Date(t).toLocaleString("nl-NL", { timeZone: ams, ...o });
  const delen = {}, alleen = "Dit werkt in het kantoor op je pc. Start dat met START.cmd.";
  let stop = { aan: false }, klok = 0, land = false, bezig = false, vorige = "";

  const zet = (vak, ...k) => vak.replaceChildren(...k.flat().filter(x => x != null && x !== false));

  // ---- Noodstop ----
  function toonStop() {
    id("noodstop").hidden = !tvwLocal || stop.aan;
    const balk = id("noodbalk");
    balk.hidden = !stop.aan;
    const nieuw = JSON.stringify(stop);
    if (nieuw === vorige) return;
    vorige = nieuw;
    balk.replaceChildren(...(stop.aan ? [node("span", {}, node("strong", {}, "NOODSTOP AAN"), " · geen nieuwe orders" + (stop.sinds ? " sinds " + tijd(stop.sinds, { weekday: "short", hour: "2-digit", minute: "2-digit" }) : "") + ". Open trades houden hun stop."),
      btn("Uitzetten", "noodstopuit", null, "")] : []));
    if (view.page === "hulp") stopDeel();
  }
  async function leesStop() {
    if (!tvwLocal) return;
    try { stop = (await tvwBridge("hulp")).noodstop; toonStop(); } catch {}
  }
  async function zetStop(aan) {
    try {
      const r = await tvwBridge("noodstop", { aan, bevestigd: true });
      stop = { aan: r.aan, sinds: r.sinds, fout: r.fout };
      toonStop();
      toast(r.fout || (aan ? "Noodstop staat aan." + (r.geannuleerd ? " " + r.geannuleerd + " wachtende order(s) teruggehaald." : "") + (r.opgepakt ? " Let op: MT5 had al " + r.opgepakt + " order(s) opgepakt." : "") : "Noodstop staat uit. Het kantoor mag weer orders plaatsen."));
    } catch (e) {
      if (aan) openModal("Noodstop niet bevestigd", node("p", {}, "Het kantoor gaf geen antwoord (" + e.message + "). Zet in MetaTrader zelf de knop Algo Trading uit. Dan kan er niets meer worden geplaatst."));
      else toast(e.message);
    }
  }
  function stopDeel() {
    zet(delen.stop, node("h2", {}, "Noodstop"),
      node("p", {}, node("span", { class: "merk " + (stop.aan ? "fout" : "goed") }, stop.aan ? "● AAN" : "● UIT"), stop.aan ? "Er gaan geen nieuwe orders uit." : "Het kantoor mag orders plaatsen."),
      stop.fout ? node("p", { class: "fout" }, stop.fout) : null,
      node("p", { class: "small" }, "De noodstop blokkeert alle nieuwe orders van het kantoor, ook na opnieuw starten. Open trades blijven staan met hun stop en doel. Loopt je live sessie, dan blijft het kantoor die stops ook opschuiven. Een trade sluiten doe je bij Trades."),
      node("div", { class: "rij" }, stop.aan ? btn("Noodstop uitzetten", "noodstopuit", null, "secondary") : btn("Noodstop aanzetten", "noodstop", null, "noodstop")));
  }

  // ---- Demo-meter ----
  // V27.58: de meter kent zes tactieken. Oude instellingen zonder tactiek horen bij 1.3. starts = hoeveel starts de test had, rood = hoe vaak een gewone start ergens in het rode gebied kwam (een lijst = fase 1 en fase 2).
  const tactieken = {
    "1.3": { naam: "1.3", kop: "Demo-meter voor 1.3", pak: tvwChalPack13, delen: tvwFundParts, tekst: "In 2018 tot en met 2022 deed 1.3 het veel slechter dan in deze jaren." },
    rustig: { naam: "de rustige trend", kop: "Demo-meter voor de rustige trend", pak: tvwRustPack, delen: tvwRustParts, tekst: "In 2018 tot en met 2022 haalde de rustige trend maar 42% van de starts binnen een jaar, in 2023 tot en met 2026 82%." },
    snel: { naam: "de snelle versie", kop: "Demo-meter voor de snelle versie", pak: tvwSnelPack, delen: tvwSnelParts, rood: "Een verloren challenge hoort bij deze tactiek: in fase 1 ging in de test 1 op de 3 verloren en in fase 2 1 op de 4. Daarom zijn er twee.", tekst: "In 2018 tot en met 2022 haalde de snelle versie met hoogstens 2 challenges 41% van de starts binnen 90 dagen, in 2023 tot en met 2026 73%." },
  };
  tactieken.plus = { naam: "1.3 Plus", kop: "Demo-meter voor 1.3 Plus", pak: tvwPlusPack, delen: tvwPlusParts, tekst: "In 2018 tot en met 2022 haalde 1.3 Plus maar 20% van de starts binnen 90 dagen, in 2023 tot en met 2026 47%." };
  tactieken.halen = { naam: "Challenge halen", kop: "Demo-meter voor Challenge halen", pak: tvwHaalPack, delen: tvwHaalParts, starts: [976, 789], rood: ["Met één challenge haalde 81 van de 100 starts fase 1 binnen 180 dagen en gingen er 10 verloren. Ook een gewone start kwam wel eens in het rode gebied: 1 op de 11.", "Van de starts die fase 1 haalden, haalde 85 van de 100 ook fase 2 en gingen er 12 verloren. In het rode gebied kwam 1 op de 20."], tekst: "In 2018 tot en met 2022 haalde Challenge halen met hoogstens drie challenges 54% van de starts binnen een half jaar, in 2023 tot en met 2026 88%." };
  tactieken.funded = { naam: "Funded houden", kop: "Demo-meter voor Funded houden", pak: tvwHoudPack, delen: tvwHoudParts, starts: 976, rood: "Geen van deze starts verloor de rekening binnen een jaar, maar 7 van de 10 stonden na een jaar wel onder de start: de winst was toen al uitbetaald. In de test werd elke twee weken uitbetaald vanaf 3% winst. Ook een gewone start kwam wel eens in het rode gebied: 1 op de 7.", tekst: "In 2018 tot en met 2022 verdiende Funded houden 0,7% per maand, in 2023 tot en met 2026 1,9%." };
  // Deze tactieken hebben een ronde. Daar komen startdatum, saldo en fase vandaan.
  const metRonde = t => ["snel", "plus", "halen", "funded"].includes(t);
  const NS = "http://www.w3.org/2000/svg";
  const svg = (tag, at, ...k) => { const n = document.createElementNS(NS, tag); for (const [a, v] of Object.entries(at)) n.setAttribute(a, v); n.append(...k); return n; };
  function grafiek(m) {
    const B = Math.max(280, Math.min(1100, delen.meter.clientWidth - 38)), H = B < 600 ? 210 : 250, L = 36, R = 6, T = 16, O = 30, hoog = m.doel || 105, nMax = Math.max(m.laatste, m.n);
    const laag = Math.floor(Math.min(90, ...m.punten.map(p => p[1])) - .5), top = Math.ceil(Math.max(hoog, ...m.punten.map(p => p[1]), ...m.lijn.map(p => p[4])) + .5);
    const x = n => L + n / nMax * (B - L - R), y = v => T + (top - v) / (top - laag) * (H - T - O);
    const rij = [[0, 100, 100, 100, 100], ...m.lijn], pad = p => p.map((q, i) => (i ? "L" : "M") + x(q[0]).toFixed(1) + " " + y(q[1]).toFixed(1)).join("");
    const eigen = m.punten[0][0] > 0 ? [[0, 100], ...m.punten] : m.punten;
    const s = svg("svg", { viewBox: `0 0 ${B} ${H}`, width: B, height: H, role: "img", "aria-label": "Stand van je demo tegenover de test, dag 0 tot " + nMax });
    for (const [v, naam] of [...(m.doel ? [[hoog, "doel"]] : []), [100, "start"], [90, "grens"]]) s.append(svg("line", { x1: L, x2: B - R, y1: y(v), y2: y(v), class: v === 100 ? "as" : "grens" }), svg("text", { x: L - 6, y: y(v) + 4, "text-anchor": "end" }, String(v)), svg("text", { x: B - R, y: y(v) - 5, "text-anchor": "end" }, naam));
    s.append(svg("path", { class: "band", d: pad(rij.map(r => [r[0], r[4]])) + pad([...rij].reverse().map(r => [r[0], r[2]])).replace("M", "L") + "Z" }));
    const stap = (B < 600 ? 30 : 15) * (m.laatste > 90 ? 2 : 1);
    for (let d = 0; d <= m.laatste; d += stap) s.append(svg("text", { x: x(d), y: H - 8, "text-anchor": d === nMax ? "end" : "middle" }, d ? "dag " + d : "0"));
    const cursor = svg("line", { y1: T, y2: H - O, class: "as", visibility: "hidden" }), [ln, lv] = eigen.at(-1);
    s.append(cursor, svg("path", { class: "eigen", d: pad(eigen) }), svg("circle", { class: "stip", cx: x(ln), cy: y(lv), r: 5 }));
    const tip = node("div", { class: "tip", hidden: true }), vak = node("div", { class: "meter" }, s, tip);
    s.addEventListener("pointermove", e => {
      const r = s.getBoundingClientRect(), n = Math.round(((e.clientX - r.left) / r.width * B - L) / (B - L - R) * nMax);
      if (n < 0 || n > nMax) return;
      const d = m.lijn.reduce((a, b) => Math.abs(b[0] - n) < Math.abs(a[0] - n) ? b : a), ik = m.punten.find(p => p[0] === n);
      cursor.setAttribute("x1", x(n)); cursor.setAttribute("x2", x(n)); cursor.setAttribute("visibility", "visible");
      tip.hidden = false; tip.textContent = "Dag " + n + (ik ? " · jij " + nl(ik[1]) : "") + " · test " + nl(d[2]) + " tot " + nl(d[4]);
      tip.style.left = Math.max(0, Math.min(r.width - tip.offsetWidth, x(n) / B * r.width - tip.offsetWidth / 2)) + "px";
    });
    s.addEventListener("pointerleave", () => { tip.hidden = true; cursor.setAttribute("visibility", "hidden"); });
    return vak;
  }
  function instelForm(m) {
    const p = tvwFundedProfile || {}, oud = m.instelling, eerste = m.eerste;
    const start = node("input", { type: "date", max: m.vandaag, value: oud?.start || eerste?.[0] || m.vandaag });
    const saldo = node("input", { type: "number", min: 1, step: "any", value: oud?.saldo || (p.start > 0 ? p.start : "") });
    const fase = node("select", {}, option("1", "Fase 1 (doel 10%)"), option("2", "Fase 2 (doel 5%)"));
    fase.value = String(oud?.fase || (p.stage === "phase2" ? 2 : 1));
    const tactiek = node("select", {}, option("halen", "Challenge halen"), option("funded", "Funded houden"), option("1.3", "1.3"), option("plus", "1.3 Plus"), option("rustig", "Rustige trend"), option("snel", "Snelle versie"));
    const nu = tvwLive.config?.strategies || [];
    tactiek.value = oud ? m.tactiek : nu.some(tvwIsHaal) ? "halen" : nu.some(tvwIsHoud) ? "funded" : nu.some(tvwIsRust) ? "rustig" : nu.some(tvwIsSnel) ? "snel" : nu.some(tvwIsPlus) ? "plus" : "1.3";
    return node("div", {}, node("div", { class: "rij" }, field("Tactiek", tactiek), field("Gestart op", start), field("Startsaldo (" + m.valuta + ")", saldo), field("Fase", fase),
      node("button", { type: "button", class: "primary", onclick: async () => {
        try { await tvwBridge("meter-instellen", { account: m.account, start: start.value, saldo: +saldo.value, fase: +fase.value, tactiek: tactiek.value }); toast("Demo-meter ingesteld."); await meterDeel(true); }
        catch (e) { toast(e.message); }
      } }, "Opslaan")));
  }
  async function meterDeel(verplicht) {
    const vak = delen.meter;
    // Niet overschrijven terwijl je de instellingen of de tabel open hebt.
    if (!verplicht && (vak.querySelector("details[open]") || vak.contains(document.activeElement))) return;
    let m;
    try { m = tvwLocal ? await tvwBridge("meter") : { reden: alleen }; } catch (e) { m = { reden: "Geen contact met het kantoor: " + e.message }; }
    const T = tactieken[m.tactiek] || tactieken["1.3"], per = v => Array.isArray(v) ? v[m.instelling.fase - 1] : v, kop = node("h2", {}, m.instelling ? T.kop : "Demo-meter");
    if (!m.verbonden) return zet(vak, kop, node("p", {}, m.reden));
    if (!m.instelling) return zet(vak, kop, node("p", {}, "Vul een keer in met welke tactiek je bent begonnen, wanneer en met welk saldo. Daarna zie je hier elke dag of je demo loopt zoals de test."), instelForm(m));
    const { kleur, titel, uitleg } = m, w = m.instelling, winst = m.vermogen - w.saldo;
    const begin = Math.max(Date.parse(w.start) - 36e5 * 2, tvwOpnieuw.vanaf), trades = tvwLearning.filter(t => String(t.account) === m.account && T.delen.includes(t.strategy) && t.position && t.at >= begin).length;
    const stil = m.n >= 7 && trades < m.norm.weinig / 2 && !["doel", "kwijt"].includes(m.oordeel);
    const pakket = tvwLive.config?.strategies || [];
    zet(vak, kop,
      node("h3", { class: kleur }, titel), node("p", {}, uitleg),
      node("p", {}, "Dag " + m.n + " · " + (m.demo ? "demo" : "LIVE") + " · vermogen " + nl(m.vermogen, 2) + " " + m.valuta + " (" + (winst >= 0 ? "+" : "") + nl(m.stand - 100, 2) + "%)" + (m.doel ? " · doel " + nl(w.saldo * m.doel / 100, 0) + " " + m.valuta : "")),
      m.n > 0 ? node("p", { class: "small" }, "In de test stonden op die dag " + Math.round(m.norm.onder) + " van de 100 starts onder het startsaldo." + (m.buiten ? " De test loopt tot dag " + m.laatste + "; daarna vergelijkt de meter met dag " + m.laatste + "." : "")) : null,
      m.n >= 3 && m.norm.midden != null && !m.buiten && !["doel", "kwijt"].includes(m.oordeel) ? node("p", { class: stil ? "let" : "small" }, "Trades van " + T.naam + " in dit kantoor: " + trades + ". In de test meestal " + Math.round(m.norm.midden) + ", zelden minder dan " + Math.round(m.norm.weinig) + "." + (stil ? " Dat is erg weinig. Klik hieronder op Controleer nu en kijk of er iets niet werkt, of dat de sessie heeft stilgestaan." : "")) : null,
      pakket.length && !pakket.includes(T.pak) ? node("p", { class: "let" }, "Bij je live sessie staat " + (T.naam === "1.3" ? "tactiek 1.3" : T.naam) + " niet aangevinkt. De meter klopt alleen voor " + T.naam + ". Wissel je van tactiek, vul hieronder dan een nieuwe start in.") : null,
      grafiek(m),
      node("div", { class: "uitleg" }, node("span", {}, node("i", { class: "l" }), "jouw rekening (start = 100)"), node("span", {}, node("i", {}), "hier zat 8 van de 10 keer de test")),
      node("details", {}, node("summary", {}, "Cijfers en uitleg"),
        node("table", {}, node("thead", {}, node("tr", {}, ...["Dag", "Ongewoon laag onder", "Laag onder", "Midden", "Onder start"].map(t => node("th", {}, t)))),
          node("tbody", {}, ...m.lijn.filter(r => r[0] % (m.laatste > 90 ? 30 : 15) === 0).map(r => node("tr", {}, ...[r[0], nl(r[1]), nl(r[2]), nl(r[3]), r[5] + "%"].map(t => node("td", {}, t)))))),
        node("p", { class: "small" }, "Vergeleken met " + (per(T.starts) || 244) + " starts van " + T.naam + " in 2023 tot en met 2026, met " + (T.starts ? "de kosten van FTMO. " : "hoge kosten. ") + (per(T.rood) || "Ook een normale start zakte in de test wel eens weg: ongeveer 1 op de 7 kwam ergens in de " + m.laatste + " dagen in het rode gebied.")),
        node("p", { class: "small" }, "Dit zegt of je demo op de test lijkt, niet of " + T.naam + " blijft verdienen. " + T.tekst + " Stort je geld bij of handel je zelf op deze rekening, dan klopt de meter niet meer.")),
      metRonde(m.tactiek) ? node("p", { class: "small" }, "Startdatum, saldo en fase komen uit de ronde bij Overzicht > Live en gaan vanzelf mee.") : null,
      node("details", {}, node("summary", {}, "Tactiek, startdatum, saldo of fase wijzigen"), instelForm(m)));
  }

  // ---- Nieuwsagenda ----
  async function agendaDeel() {
    const kal = tvwLocal || tvwCalendar.at ? await tvwNews() : tvwCalendar, nu = Date.now(), vers = nu - kal.at < 6 * 36e5;
    const lijst = kal.events.filter(e => e.time > nu - 9e5 && (land ? ["High", "Medium"].includes(e.impact) : e.impact === "High" && e.country === "USD")).slice(0, 30);
    const eerst = kal.events.find(e => e.impact === "High" && e.country === "USD" && e.time > nu - 9e5), over = eerst ? eerst.time - nu : 0;
    const dicht = eerst && over <= 18e5, duur = ms => { const m = Math.round(ms / 6e4), u = Math.floor(m / 60); return u >= 24 ? Math.floor(u / 24) + " d " + u % 24 + " u" : u ? u + " u " + m % 60 + " min" : m + " min"; };
    zet(delen.agenda, node("h2", {}, "Nieuwsagenda"),
      !vers ? node("p", { class: "fout" }, "De agenda is niet opgehaald. Zolang dat zo is, plaatst het kantoor geen nieuwe orders.") :
        dicht ? node("p", { class: "let" }, node("strong", {}, eerst.title), " is " + (over > 0 ? "over " + duur(over) : "net geweest") + ". Nieuwe orders voor goud en bitcoin wachten tot " + tijd(eerst.time + 9e5, { hour: "2-digit", minute: "2-digit" }) + ".") :
          node("p", {}, eerst ? ["Volgende grote dollarbericht: ", node("strong", {}, eerst.title), " over " + duur(over) + "."] : "Deze week komt er geen groot dollarnieuws meer."),
      node("p", { class: "small" }, "Rond groot dollarnieuws plaatst het kantoor al geen nieuwe orders voor goud en bitcoin: van 30 minuten ervoor tot 15 minuten erna. Open trades blijven staan. Tijden zijn Nederlandse tijd."),
      lijst.length ? node("table", {}, node("thead", {}, node("tr", {}, ...["Wanneer", "Bericht", "Verwacht", "Vorige"].map(t => node("th", {}, t)))),
        node("tbody", {}, ...lijst.map(e => node("tr", {}, node("td", {}, tijd(e.time, { weekday: "short", hour: "2-digit", minute: "2-digit" })),
          node("td", {}, (land ? e.country + " · " : "") + e.title + (land && e.impact === "Medium" ? " (middel)" : "")), node("td", {}, e.forecast || "-"), node("td", {}, e.previous || "-"))))) : null,
      node("label", { class: "check" }, node("input", { type: "checkbox", checked: land, onchange: e => { land = e.target.checked; agendaDeel(); } }), "Ook andere landen en middelgroot nieuws"));
  }

  // ---- Controle ----
  function controleDeel(uit, tekst) {
    const teken = { goed: "✓ Goed", let: "! Let op", fout: "✗ Fout" }, fout = uit?.regels.filter(r => r.stand === "fout").length, let_ = uit?.regels.filter(r => r.stand === "let").length;
    zet(delen.controle, node("h2", {}, "Controle"),
      node("p", {}, tekst || (!uit ? "Kijkt of MT5, de EA, de koersen, de historie en de agenda werken." : fout ? fout + (fout === 1 ? " punt werkt" : " punten werken") + " niet. Los dat eerst op." : let_ ? "Alles werkt. " + let_ + (let_ === 1 ? " punt vraagt" : " punten vragen") + " aandacht." : "Alles werkt.")),
      node("div", { class: "rij" }, node("button", { type: "button", class: "primary", disabled: bezig, onclick: controleer }, bezig ? "Bezig…" : uit ? "Opnieuw controleren" : "Controleer nu")),
      uit ? node("table", {}, node("tbody", {}, ...uit.regels.map(r => node("tr", {}, node("td", {}, node("span", { class: "merk " + r.stand }, teken[r.stand])), node("td", {}, r.naam), node("td", {}, r.tekst, r.doe ? node("span", { class: "doe" }, r.doe) : null))))) : null,
      uit ? node("p", { class: "small" }, "Gemeten om " + tijd(uit.at, { hour: "2-digit", minute: "2-digit", second: "2-digit" }) + ".") : null);
  }
  async function controleer() {
    if (bezig) return;
    if (!tvwLocal) return controleDeel(null, alleen);
    bezig = true; controleDeel(null, "Bezig met controleren…");
    let uit = null, tekst;
    try {
      uit = await tvwBridge("controle", undefined, { signal: AbortSignal.timeout(30000) });
      const regel = (naam, stand, t, doe) => uit.regels.push({ naam, stand, tekst: t, doe }), pakket = tvwLive.config?.strategies || [], prof = tvwFundedProfile || {}, regels = tvwFundedRules(prof);
      const met13 = pakket.includes(tvwChalPack13), metRust = !met13 && pakket.some(tvwIsRust), metPlus = !met13 && !metRust && pakket.some(tvwIsPlus), metSnel = !met13 && !metRust && !metPlus && pakket.some(tvwIsSnel), hoofd = pakket.some(tvwIsHaal) ? "Challenge halen" : pakket.some(tvwIsHoud) ? "Funded houden" : "", eigen = metSnel || metPlus || !!hoofd, mee = met13 || metRust || eigen;
      const naam = hoofd ? hoofd : metRust ? "de rustige trend" : metSnel ? "de snelle versie" : metPlus ? "1.3 Plus" : "1.3", Naam = naam[0].toUpperCase() + naam.slice(1), markten = tvwLive.config?.markets || [];
      const term = await tvwReadTerminal(), pct = n => nl(n, 2) + "%";
      const apart = hoofd ? hoofd : pakket.some(tvwIsRust) ? "De rustige trend" : pakket.some(tvwIsSnel) ? "De snelle versie" : pakket.some(tvwIsPlus) ? "1.3 Plus" : "", samen = apart && pakket.length > 1, live = (metRust || eigen) && term?.demo === false;
      regel("Tactiek", live ? "fout" : mee && !samen ? "goed" : "let",
        live ? Naam + " is aangevinkt, maar dit is een rekening met echt geld. Daar start hij niet." : samen ? apart + " staat aan samen met een andere tactiek. Dat is niet getest en start niet." : mee ? Naam + " is aangevinkt." : "Challenge halen, Funded houden of een van de andere geteste tactieken is niet aangevinkt.",
        live ? "Kies een andere tactiek of open een demorekening in MT5." : samen ? "Vink bij Overzicht > Live > Meer instellingen > Strategieën maar één tactiek aan." : mee ? "" : "Kies er een bij Overzicht > Live.");
      if (mee) {
        const mist = ["XAU/USD", "BTC/USD"].filter(x => !markten.includes(x));
        regel("Markten voor " + naam, mist.length ? "let" : "goed", mist.length ? mist.join(" en ") + " staat niet aan." : "Goud en bitcoin staan aan.", mist.length ? "Vink hem aan bij Overzicht > Live > Meer instellingen > Markten." : "");
        const s = tvwLive.session, loopt = s?.active || s?.wacht || tvwElders, c = (loopt ? s : tvwLive)?.config || {}, anders = [
          !c.auto && "automatisch traden staat uit", c.interval > 60 && "kijkt maar elke " + nl(c.interval / 60, 0) + " minuten", c.open < 8 && "hooguit " + c.open + " trades tegelijk",
          c.total < 20 && "hooguit " + c.total + " trades per dag", c.losses < 10 && "stopt na " + c.losses + " verliezen", c.cooldown > 0 && c.cooldown + " minuten pauze na een trade", !c.doorlopend && term?.demo !== false && "loopt niet vanzelf door"].filter(Boolean);
        regel("Instellingen van de sessie", anders.length ? "let" : "goed", anders.length ? "Wijkt af van de test: " + anders.join(", ") + "." : "Zoals in de test.", anders.length ? (loopt ? "Stop de sessie bij Overzicht > Live, klik" : "Klik bij Overzicht > Live") + " op " + naam + " en start " + (loopt ? "hem opnieuw." : "de sessie.") : "");
        // De snelle versie en 1.3 Plus gebruiken het Funded-profiel niet. Fase en startsaldo staan in hun eigen ronde.
        const ronde = eigen ? window.tvwSnel ? tvwSnel.kort(term?.account) : { goed: false, tekst: "Het bestand snel.js ontbreekt.", doe: "Pak de hele kantoormap opnieuw uit." } : null;
        if (ronde) regel("Ronde", ronde.goed ? "goed" : "let", ronde.tekst, ronde.doe || "");
        const goed = [5, 10].includes(+regels.target) && prof.start > 0;
        if (!eigen) regel("Fase en startsaldo", goed ? "goed" : "let", goed ? "Doel " + regels.target + "% vanaf " + nl(prof.start, 0) + "." : "Doel of startsaldo ontbreekt.", goed ? "" : "Vul bij Funded FTMO 2-Step, de fase en je startsaldo in. Anders " + (metRust ? "werken de rem en de stop bij het doel niet." : "rekent 1.3 voorzichtiger en werkt de stop bij het doel niet."));
        const vermogen = term?.equity, scheef = !eigen && goed && vermogen > 0 && Math.abs(vermogen / prof.start - 1) > .13;
        if (scheef) regel("Startsaldo en MT5", "let", "Bij Funded staat een startsaldo van " + nl(prof.start, 0) + ", maar MT5 heeft nu " + nl(vermogen, 0) + " " + term.currency + ".", "Vul bij Funded het startsaldo van deze rekening in. De rem en het plafond rekenen daarmee.");
        const goud = await tvwLoadGoldLong();
        const f = metSnel ? null : await tvwUpdateShadow(goud, metRust);
        if (f) regel("Filter van " + naam, f.ok === null ? "let" : "goed", f.ok === null ? "Kan niet rekenen: " + f.reason + ". " + Naam + " gebruikt daarom half risico." : f.ok ? "Vol risico." : "Half risico, want de resultaatlijn staat onder haar gemiddelde. Dat hoort zo.", "");
        // Kleinste lot bij de stop van de trend: 3 keer het gemiddelde uurbereik. Rustige trend: de middelste stop in de test was 5,5 keer (goud) en 7 keer (bitcoin), 1 op de 10 was 1,4 keer zo ruim.
        const lot = [["Goud", "XAU/USD", goud?.H1, metRust ? 5.5 : 3], ["bitcoin", "BTC/USD", tvwBtcLong?.H1, metRust ? 7 : 3]].map(([wat, m, h, k]) => [wat, h?.length ? tvwLotUnit(m, k * tvwH1Atr(h), term) : null]).filter(x => x[1]);
        if (lot.length) {
          const groot = lot.filter(x => x[1] * (metRust ? 1.4 : 1) > tvwLotMax);
          regel("Kleinste lot", !groot.length ? "goed" : metRust ? "let" : "fout", lot.map(([wat, u]) => wat + " " + pct(u)).join(", ") + " risico per 0,01 lot" + (metRust ? " bij een gewone stop." : "."),
            !groot.length ? "" : metRust ? "Bij een ruimere stop komt dat boven 0,90% en dan plaatst het kantoor geen order. Een deel van de trades valt op deze rekening dus weg. Neem een demo met een hoger saldo, liefst 50.000 of meer." : "Boven 0,90% plaatst het kantoor geen order. Deze rekening is daar te klein voor.");
        }
        // Grootste lot: de Azië-trade heeft de kleinste stop. De EA laat standaard hooguit 1 lot goud toe (MaxLots).
        const een = goud?.H1 ? tvwLotUnit("XAU/USD", tvwFundRows(goud.H1, goud.M15).at(-1)?.s.dist, term) : null, lots = een ? (hoofd === "Funded houden" ? tvwHoudRisk : tvwAzieGewicht[eigen ? tvwSnelAzie : tvwFundAsia]) / een * tvwLotMin : 0;
        if (!metRust && lots > 1) regel("Grootste lot", "let", "De Azië-trade wil op deze rekening tot " + nl(lots, 1) + " lot goud.", "Zet MaxLots bij de Inputs van TeamVanWijk op 5. Anders wordt die trade kleiner dan in de test. Staat hij al op 5, dan is het goed.");
      }
      regel("Leren van trades", tvwSettings.leerVast ? "let" : "goed", tvwSettings.leerVast ? "Grijpt in bij 1.0 tot en met 1.3, 1.3 Plus, de rustige trend en de snelle versie. In de test zakte 1.3 daardoor van 53% naar 40% geslaagde starts." : "Kijkt bij 1.0 tot en met 1.3, 1.3 Plus, de rustige trend en de snelle versie alleen mee, zoals in de test.", tvwSettings.leerVast ? "Zet het vinkje uit bij Overzicht > Live > Meer instellingen > Leren van trades." : "");
    } catch (e) { tekst = "Controleren lukte niet: " + e.message; }
    bezig = false; controleDeel(uit, tekst);
  }

  // ---- Pagina ----
  function pagina() {
    clearTimeout(klok);
    if (!delen.vak) {
      for (const k of ["meter", "stop", "telefoon", "agenda", "controle"]) delen[k] = node("section", { class: "panel" + (["meter", "controle"].includes(k) ? " breed" : ""), "data-deel": k });
      delen.vak = node("div", { class: "hulp" }, delen.meter, delen.stop, delen.telefoon, delen.agenda, delen.controle);
      controleDeel(null);
    }
    if (delen.vak.parentNode !== id("fullview")) id("fullview").replaceChildren(delen.vak);
    stopDeel(); window.tvwTelefoon?.toon(delen.telefoon); vernieuw(true);
  }
  function vernieuw(eerste) {
    clearTimeout(klok);
    if (view.page !== "hulp") return;
    Promise.allSettled([meterDeel(eerste === true), agendaDeel()]).then(() => { clearTimeout(klok); if (view.page === "hulp") klok = setTimeout(vernieuw, 20000); });
  }
  renderFull = () => { if (view.page === "hulp") { if (delen.vak?.parentNode !== id("fullview")) pagina(); } else oudeFull(); };
  Object.assign(actions, {
    hulp: () => { nav("hulp"); pagina(); },
    noodstop: () => zetStop(true),
    noodstopuit: () => openModal("Noodstop uitzetten?", node("p", {}, "Daarna mag het kantoor weer nieuwe orders plaatsen als je live sessie loopt."),
      node("button", { type: "button", class: "primary", onclick: () => { closeModal(); zetStop(false); } }, "Ja, uitzetten")),
  });
  let maat = 0;
  addEventListener("resize", () => { clearTimeout(maat); maat = setTimeout(() => { if (view.page === "hulp") meterDeel(); }, 300); });
  toonStop(); leesStop(); setInterval(leesStop, 5000);
})();
