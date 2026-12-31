// V27.55: het deel Team op je telefoon bij Controle, en elke 15 seconden een korte stand voor de telefoonpagina (telefoon.cjs). Leest alleen.
(() => {
  "use strict";
  let vak = null, vorige = "", bezig = false, hulp = null;

  // ---- V27.56: waarom er nu wel of geen trade komt ----
  // Alles komt uit de laatste echte beoordeling (tvwResults) en het logboek. Hier wordt niets opnieuw beslist.
  const MARKT = { "XAU/USD": "Goud", "BTC/USD": "Bitcoin" }, KWARTIER = 9e5;
  const g = n => new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 2, minimumFractionDigits: 2 }).format(n), klok = t => new Date(t).toLocaleTimeString("nl-NL", { timeZone: "Europe/Amsterdam", hour: "2-digit", minute: "2-digit" });
  const ROUTINE = /geen bevestigde setup met minstens 2 punten/;
  function trend(x, markt) {
    const w = x.wacht;
    if (!w) return x.state === "NU" ? "Het instappunt is geraakt." : /eenheden lopen al/.test(x.reason) ? "Dit deel heeft al het maximum aan trades open." : /volgende uurslot/.test(x.reason) ? "Wacht op het volgende hele uur met koersen." : x.reason;
    const wat = w.eenheid > 1 ? "voor trade " + w.eenheid + " van " + w.van : "het hoogste punt van de laatste " + w.uur + " uur";
    if (w.laat) return markt + " is al te ver boven het instappunt van " + g(w.niveau) + ". Te laat om nog in te stappen.";
    return "Koopt zodra " + markt.toLowerCase() + " " + g(w.niveau) + " raakt (" + wat + "). Nu " + g(w.koers) + ", nog " + g(w.niveau - w.koers) + " (" + g((w.niveau / w.koers - 1) * 100) + "%).";
  }
  function azie(naam, s, nu) {
    const dag = Math.floor(nu / 864e5) * 864e5, open = dag + 72e5, dicht = open + KWARTIER, werkdag = t => ![0, 6].includes(new Date(t).getUTCDay());
    const venster = "van " + klok(open) + " tot " + klok(dicht) + " uur";
    if (!werkdag(nu)) return "Handelt alleen op werkdagen, " + venster + ".";
    if (nu < open) return "Kijkt vandaag " + venster + ". Daarvoor doet dit deel niets.";
    const order = tvwLearning.find(x => x.strategy === naam && x.at >= open && String(x.account) === String(s?.account || tvwTerminal?.account));
    if (order) return "Heeft vandaag om " + klok(order.at) + " een order gestuurd. Morgen weer een nieuwe kans.";
    if (nu < dicht) return "Kijkt nu, tot " + klok(dicht) + " uur.";
    // Een sessie van voor V27.56 heeft geen starttijd; dan telt de eerste regel van het logboek, als die er nog staat.
    if ((s.start ?? s.log.find(x => x.line.startsWith("Tactiek: "))?.at ?? 0) > open) return "Vandaag niet gekeken: de sessie begon pas na " + klok(open) + " uur.";
    // Dezelfde keuze als bij het instappen, op dezelfde koersen.
    const k = tvwGoldLong?.rows ? tvwFundPick(tvwGoldLong.rows, dag / 864e5) : null, morgen = " Dit deel kijkt alleen " + venster + ".";
    if (!k) return "De lange goudhistorie ontbreekt nog." + morgen;
    if (!k.signal?.dir) return "Vandaag was er geen signaal." + morgen;
    if (!k.pick) return "Vandaag geen trade: niet duidelijk genoeg welke kant de beste was." + morgen;
    const regel = s.log.find(x => x.at >= open && x.at < dicht && x.line.startsWith("XAU/USD · ") && !/ · (LONG|SHORT) · /.test(x.line) && !ROUTINE.test(x.line));
    return "Er was vandaag een signaal, maar er kwam geen order. " + (regel ? "Reden: " + regel.line.slice(10) : "De reden staat niet meer in het logboek.") + morgen;
  }
  // Redenen die voor alles tegelijk gelden.
  function algemeen(s, cfg, nu) {
    if (!s?.active) return "Er loopt geen sessie, dus het team opent niets.";
    if (!cfg.auto) return "De sessie geeft alleen signalen en plaatst geen orders.";
    const ronde = tvwFundRonde() && window.tvwSnel ? tvwSnel.mag() : "";
    if (ronde) return ronde;
    const vers = s.log.find(x => nu - x.at < Math.max(150, 2.5 * cfg.interval) * 1000 && /dagverlieslimiet bereikt|verliezen in 24 uur|fasedoel gehaald|^MT5-verbinding of account/.test(x.line));
    return vers ? vers.line : "";
  }
  function waarom(s, cfg, nu = Date.now()) {
    if (!s?.active) return { nee: algemeen(s, cfg, nu), markten: [] };
    const tactieken = tvwLiveTactics(cfg), alles = algemeen(s, cfg, nu);
    return { nee: alles, markten: (cfg.markets || []).map(m => {
      const r = tvwResults[m], naam = MARKT[m] || m, nieuws = tvwMarketNews(m, nu), oud = !r || nu - r.at > Math.max(300, 3 * cfg.interval) * 1000;
      const nee = alles ? "" : !tvwMarketOpen(m, nu) ? "De markt is nu dicht." : !nieuws.current ? "De nieuwskalender is te oud. Het team wacht tot die weer klopt." : nieuws.block ? "Groot nieuws om " + klok(nieuws.block.time) + " uur: " + nieuws.block.title + ". Het team wacht tot een kwartier erna." :
        tvwFundRonde() && window.tvwSnel?.pauze(m) ? "Blijft dicht door " + tvwSnel.pauze(m) + "." : oud ? "Het team heeft hier nog niet naar gekeken, of de koers is te oud." : "";
      const delen = oud ? [] : r.strategies.filter(x => tactieken.includes(x.name)).map(x => {
        const p = tvwFundPlan[x.name], a = x.name in tvwAzieGewicht;
        // Onderdelen voor een andere markt horen hier niet bij.
        if (p && p.market !== m || a && m !== "XAU/USD") return null;
        // V27.59: het instappunt gaat ook als getal mee, voor de lijn in de grafiek. Niet als het te laat is of het maximum al loopt.
        return { naam: p ? "Trend" : a ? "Azië" : x.name, tekst: p ? trend(x, naam) : a ? azie(x.name, s, nu) : x.reason, ...(p && x.wacht && !x.wacht.laat ? { niveau: x.wacht.niveau } : {}) };
      }).filter(Boolean);
      // Signaal geraakt maar toch geen order: de reden van de laatste ronde.
      const fout = !oud && !nee && !alles && r.direction !== "WACHTEN" && s?.log.find(x => nu - x.at < 15e4 && x.line.startsWith(m + " · ") && !/ · (LONG|SHORT) · /.test(x.line) && !ROUTINE.test(x.line));
      return { naam, code: m.replace("/", ""), at: r?.at || 0, nee: nee || (fout ? "Er was een signaal, maar geen order: " + fout.line.slice(m.length + 3) : ""), delen };
    }) };
  }

  // ---- Wat de telefoon van het kantoorvenster krijgt ----
  function verslag() {
    const s = tvwLive.session, loopt = !!(s?.active || s?.wacht), cfg = (loopt ? s : tvwLive).config || {}, namen = cfg.strategies || [], account = String(s?.account || tvwTerminal?.account || "");
    const zonder = x => { const t = String(x ?? ""); return account.length > 3 ? t.replaceAll(account, "van MT5") : t; };
    const uit = { tactiek: namen.length === 1 ? tvwKeuzes.find(k => k.goed.strategies[0] === namen[0])?.naam || namen[0] : namen.length ? namen.length + " tactieken" : "", fase: "", uitleg: "", signalen: loopt && !cfg.auto, vanaf: tvwOpnieuw.vanaf, waarom: null, regels: [],
      meldingen: (s?.log || []).slice(0, 15).map(x => ({ at: x.at, tekst: zonder(x.line), n: x.n || 1 })) };
    // Dezelfde regels als de tegel bij Overzicht > Live, dus de telefoon rekent zelf niets uit.
    const eigen = namen.length === 1 && [tvwIsHaal, tvwIsHoud, tvwIsPlus, tvwIsSnel].some(f => f(namen[0])), tegel = eigen ? window.tvwSnel?.tegel() : null;
    if (tegel) {
      const kop = tegel.querySelector("strong")?.textContent.split(" · ").slice(1).join(" · ") || "";
      uit.fase = kop.startsWith("rekening") ? "" : kop;
      uit.uitleg = zonder([...tegel.children].find(x => x.tagName === "P" && !x.className)?.textContent);
      uit.regels = [...tegel.querySelectorAll(".tvw-grid>div")].map(d => [d.children[0]?.textContent || "", zonder(d.children[1]?.textContent)]);
    }
    try { uit.waarom = JSON.parse(zonder(JSON.stringify(waarom(s, cfg)))); } catch (e) { console.error("Telefoon: " + e.message); }
    return uit;
  }
  async function stuur() {
    // Loopt de sessie in een ander venster, dan vertelt dat venster het.
    if (!tvwLocal || tvwElders) return;
    try { await tvwBridge("telefoon-stand", verslag()); } catch {}
  }

  // ---- Het deel bij Controle ----
  const plaatje = (pad, naam) => {
    const NS = "http://www.w3.org/2000/svg", s = document.createElementNS(NS, "svg"), p = document.createElementNS(NS, "path"), n = Math.max(...pad.match(/M\d+/g).map(q => +q.slice(1))) + 9;
    for (const [a, v] of Object.entries({ viewBox: `-4 -4 ${n} ${n}`, width: 230, height: 230, role: "img", "aria-label": naam, style: "background:#fff;border-radius:8px;max-width:100%", "shape-rendering": "crispEdges" })) s.setAttribute(a, v);
    p.setAttribute("d", pad); p.setAttribute("fill", "#000"); s.append(p); return s;
  };
  function teken(x) {
    const nieuw = JSON.stringify(x);
    if (nieuw === vorige) return;
    vorige = nieuw;
    const a = x.veilig || x.adressen?.[0], knop = (naam, aan, klas) => node("button", { type: "button", class: klas, onclick: () => zet({ aan }) }, naam);
    vak.replaceChildren(...[node("h2", {}, "Team op je telefoon"),
      node("p", {}, node("span", { class: "merk " + (a ? "goed" : "let") }, a ? "● AAN" : x.aan ? "● WACHT" : "● UIT"), a ? "Scan de code met de camera van je telefoon." : x.aan ? "Tailscale draait nog niet op deze computer." : "Je tactiek, saldo, trades en meldingen op je telefoon. Alleen kijken."),
      x.fout ? node("p", { class: "fout" }, x.fout) : null,
      a ? plaatje(a.qr, "QR-code voor je telefoon") : null,
      a ? node("p", { class: "small" }, "Zet de pagina daarna op je beginscherm. Op iPhone via Delen, op Android via het menu met de puntjes. Deel deze code met niemand: wie hem heeft en in jouw Tailscale zit, kan meekijken.") : null,
      a && !x.veilig ? node("div", {}, node("h3", {}, "Melding bij elke trade"), node("p", { class: "small" }, "Je telefoon staat meldingen alleen toe via een beveiligd adres. Tailscale maakt dat voor je. Daarna scan je een nieuwe code. De naam van deze computer bij Tailscale komt dan in een openbare lijst van beveiligde adressen; openen kan nog steeds alleen jij."),
        x.hulp ? node("p", { class: "let" }, x.hulp.fout, " ", x.hulp.link ? node("a", { href: x.hulp.link, target: "_blank", rel: "noopener noreferrer" }, "Open Tailscale") : "") : null, node("button", { type: "button", class: "primary", onclick: () => zet({ meldingen: true }) }, "Meldingen mogelijk maken")) : null,
      a && x.veilig ? node("p", {}, x.telefoons ? "Meldingen bij elke trade gaan naar " + x.telefoons + (x.telefoons === 1 ? " telefoon." : " telefoons.") : "Dit is de code voor de pagina met meldingen. Scan hem, zet de pagina op je beginscherm, open hem daar en tik op Meldingen aanzetten. De eerste keer kan openen een halve minuut duren.") : null,
      x.aan && x.muur === false ? node("p", { class: "let" }, "De firewall van Windows kon niet worden aangepast. Opent de pagina niet op je telefoon? Zet de telefoon hier uit, sluit het zwarte venster, start START-VPS.cmd met rechtsklik > Als administrator uitvoeren en zet hem weer aan.") : null,
      !a ? node("ol", { class: "small" }, ...["Installeer Tailscale op deze computer (tailscale.com/download) en log in.", "Installeer Tailscale op je telefoon en log in met hetzelfde account.", x.aan ? "Wacht een halve minuut. De code verschijnt hier vanzelf." : "Klik hieronder op Telefoon aanzetten en scan de code."].map(t => node("li", {}, t))) : null,
      node("div", { class: "rij" }, x.aan ? knop("Telefoon uitzetten", false, "secondary") : knop("Telefoon aanzetten", true, "primary")),
      x.aan ? node("p", { class: "small" }, "Uitzetten maakt de code ongeldig. Zet je hem weer aan, dan scan je een nieuwe.") : null].filter(Boolean));
  }
  const mis = e => teken({ aan: false, adressen: [], fout: "Geen contact met het kantoor: " + e.message });
  async function ververs() {
    if (!vak || bezig || view.page !== "hulp") return;
    if (!tvwLocal) return teken({ aan: false, adressen: [], fout: "Dit werkt in het kantoor op je pc of VPS." });
    try { const x = await tvwBridge("telefoon"); if (!bezig) teken({ ...x, hulp: x.veilig || !x.aan ? null : hulp }); } catch (e) { mis(e); }
  }
  async function zet(o) {
    if (bezig) return;
    bezig = true;
    try { const x = await tvwBridge("telefoon-zet", o, { signal: AbortSignal.timeout(75000) }); hulp = x.hulp || null; teken(x); toast(o.meldingen ? x.veilig ? "Scan nu de nieuwe code." : "Er is nog een stap nodig." : o.aan ? "De telefoonpagina staat aan." : "De telefoonpagina staat uit."); } catch (e) { toast(e.message); }
    bezig = false;
  }
  window.tvwTelefoon = { toon(plek) { vak = plek; ververs(); }, verslag, waarom };
  setInterval(stuur, 15000); setTimeout(stuur, 4000); setInterval(ververs, 10000);
})();
