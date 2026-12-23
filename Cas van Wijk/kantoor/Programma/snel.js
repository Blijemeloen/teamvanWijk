// De ronde van twee tactieken, allebei alleen voor een demorekening:
// - de snelle versie (V27.49): hoogstens 2 challenges na elkaar, allebei met hetzelfde vaste risico;
// - 1.3 Plus (V27.51): 1 challenge zonder tijdslimiet, met de rem en het filter van 1.3 (onderzoek ronde 117).
// Boven staan de rekenregels (onderzoek ronde 107 en 115), los van scherm en MT5, zodat onderzoek/checks precies deze code toetst.
// Onder staat het kantoordeel. Dat gebruikt functies uit Team-van-Wijk.html, maar pas als het kantoor draait.
(wereld => {
  "use strict";
  const UUR = 36e5, DAG = 864e5;
  // doel, verlies, dagverlies en handelsdagen zijn de regels van FTMO 2-Step. nakijken = hele dagen tussen fase 1 en 2, perDag = dagen extra per handelsdag die nog ontbreekt.
  // idee = grootste verlies in % van het startsaldo voor alles in een markt en een richting. Blijft er minder dan minDeel van een trade over, dan komt die trade niet.
  const REGELS = { challenges: 2, dagen: 90, doel: { 1: 10, 2: 5 }, verlies: 10, dagverlies: 5, handelsdagen: 4, perDag: 1.4, nakijken: 2, idee: 2, minDeel: .25 };
  const KLAAR = ["gehaald", "kwijt", "tijd"];
  // Wat per tactiek verschilt. Een ronde zonder soort is van de snelle versie.
  const SOORT = { snel: { naam: "Snelle versie", challenges: REGELS.challenges, dagen: REGELS.dagen }, plus: { naam: "1.3 Plus", challenges: 1, dagen: Infinity } };
  const soortVan = r => r?.soort === "plus" ? "plus" : "snel", vanSoort = r => SOORT[soortVan(r)], meer = r => vanSoort(r).challenges > 1;

  // Dagen lopen van middernacht tot middernacht in Nederland, zoals bij FTMO.
  const datum = new Intl.DateTimeFormat("sv-SE", { timeZone: "Europe/Amsterdam", year: "numeric", month: "2-digit", day: "2-digit" });
  const nederland = {
    dag: t => datum.format(t),
    // Begin van de dag die n dagen na de dag van t komt. Nederland loopt 2 uur (zomer) of 1 uur (winter) voor op UTC.
    middernacht(t, n) {
      const basis = Date.parse(datum.format(t)) + n * DAG, dag = new Date(basis).toISOString().slice(0, 10);
      return basis - (datum.format(basis - 2 * UUR) === dag ? 2 : 1) * UUR;
    },
  };
  const nl = (n, d = 2) => new Intl.NumberFormat("nl-NL", { minimumFractionDigits: d, maximumFractionDigits: d }).format(n);
  const moment = t => new Date(t).toLocaleString("nl-NL", { timeZone: "Europe/Amsterdam", weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  // Doel en grens op hele centen, het doel naar boven afgerond.
  const doelVan = r => Math.ceil(r.start * (100 + REGELS.doel[r.fase]) - 1e-6) / 100, grensVan = r => Math.round(r.start * (100 - REGELS.verlies)) / 100;
  const naam = r => meer(r) ? "Challenge " + r.poging + ", fase " + r.fase : "Fase " + r.fase, deze = r => meer(r) ? "Challenge " + r.poging : "De challenge";

  // dag = dagresultaat dat al op de rekening stond bij het begin. Dat hoort niet bij deze challenge en gaat die dag van het dagverlies af (basis).
  function begin({ account, nu, saldo, dag = 0, soort = "snel" }, klok = nederland) {
    if (!/^\d{1,20}$/.test(String(account)) || !(nu > 0) || !(saldo > 0) || !Number.isFinite(dag)) throw Error("Rekening, saldo of dagresultaat ontbreekt.");
    const r = { v: 1, ...(soort === "plus" ? { soort } : {}), account: String(account), begin: nu, poging: 1, fase: 1, start: saldo, vanaf: nu, basis: { dag: klok.dag(nu), geld: dag }, status: "loopt", sluit: null, tot: null, straks: null, dagen: [], idee: {}, log: [] };
    r.log.push({ at: nu, tekst: naam(r) + " begint met saldo " + nl(saldo) + "." });
    return r;
  }
  const geldig = r => !!r && r.v === 1 && /^\d{1,20}$/.test(r.account) && r.begin > 0 && r.vanaf >= r.begin && r.start > 0 && [1, 2].includes(r.fase) && r.poging >= 1 && r.poging <= vanSoort(r).challenges && [undefined, ...Object.keys(SOORT)].includes(r.soort) &&
    ["loopt", "sluit", "wacht", ...KLAAR].includes(r.status) && (r.status !== "wacht" || r.tot > 0 && !!r.straks) && Array.isArray(r.dagen) && Array.isArray(r.log) && !!r.idee && typeof r.idee === "object";

  // Een idee leeft zolang er een trade open staat of de laatste korter dan een uur geleden dichtging. Een trade in die tijd hoort er nog bij, ook wat al gesloten is.
  const leeft = (q, t) => q.some(x => x.tot == null || x.tot + UUR > t);
  function keten(rij, nu) {
    let q = [];
    for (const x of [...rij].sort((a, b) => a.van - b.van)) { if (!leeft(q, x.van)) q = []; q.push(x); }
    return leeft(q, nu) ? q : [];
  }
  const vandaag = (r, nu, dag, klok = nederland) => dag - (r.basis?.dag === klok.dag(nu) ? r.basis.geld : 0);
  // Wat er nog bij kan voordat dit idee 2% van het startsaldo verliest als alles op zijn stop sluit. Een trade zonder stop laat niets over.
  const ruimte = (r, idee, nu) => r.start * REGELS.idee / 100 + keten(r.idee[idee] || [], nu).reduce((s, x) => s + (x.geld ?? -Infinity), 0);
  // wil = risico in % van het vermogen. Uitkomst: het risico dat mag en de ruimte die er is, allebei in % van het vermogen.
  function maat(r, idee, nu, vermogen, wil) {
    const over = Math.max(0, ruimte(r, idee, nu)) / vermogen * 100;
    return { ruimte: over, risico: over < wil * REGELS.minDeel ? 0 : Math.min(wil, over) };
  }
  // Houdt bij welke trades bij welk idee horen en op welke dagen er een trade is geopend.
  function boek(r, m, klok) {
    const per = new Map(), open = new Set(), dagen = new Set(r.dagen);
    const zet = (idee, x) => { if (!per.has(idee)) per.set(idee, new Map()); per.get(idee).set(x.id, x); };
    for (const [idee, rij] of Object.entries(r.idee)) for (const x of rij) zet(idee, { ...x });
    for (const p of m.posities) {
      open.add(p.id); dagen.add(klok.dag(p.opened));
      zet(p.market + ":" + p.side, { id: p.id, van: p.opened, tot: null, geld: p.sl > 0 && Number.isFinite(p.slMoney) ? p.slMoney + (+p.swap || 0) : null });
    }
    for (const c of m.gesloten) {
      const idee = c.market + ":" + c.side;
      if (open.has(c.id) || !per.get(idee)?.has(c.id) && !(c.opened >= r.vanaf - 6e4)) continue;
      dagen.add(klok.dag(c.opened));
      zet(idee, { id: c.id, van: c.opened, tot: c.closed, geld: c.pnl });
    }
    r.idee = {};
    for (const [idee, trades] of per) {
      // Net gesloten en nog geen uitslag uit MT5: tot die er is telt het verlies bij de stop.
      for (const x of trades.values()) if (x.tot == null && !open.has(x.id)) x.tot = m.nu;
      const q = keten([...trades.values()], m.nu);
      if (q.length) r.idee[idee] = q;
    }
    r.dagen = [...dagen].sort();
  }

  // Eén stap, elke ronde van de sessie. m = {nu, saldo, vermogen, dag, open, posities, gesloten}: dag is het dagresultaat vanaf het saldo om middernacht
  // (open resultaat telt mee), open het aantal eigen trades, posities en gesloten alle trades van de rekening.
  // Uitkomst: de nieuwe stand, regels voor het logboek, en dicht=true als alle eigen trades dicht moeten.
  function stap(oud, m, klok = nederland) {
    if (![m.nu, m.saldo, m.vermogen, m.dag, m.open].every(Number.isFinite)) throw Error("Saldo, vermogen of dagresultaat ontbreekt.");
    const r = structuredClone(oud), regels = [];
    const zeg = tekst => { regels.push(tekst); r.log = [{ at: m.nu, tekst }, ...r.log].slice(0, 40); };
    if (["loopt", "sluit"].includes(r.status)) {
      boek(r, m, klok);
      const weg = m.vermogen <= grensVan(r) ? "vermogen " + nl(m.vermogen) + " is " + REGELS.verlies + "% onder de start" : vandaag(r, m.nu, m.dag, klok) <= -r.start * REGELS.dagverlies / 100 ? "het verlies van vandaag is " + REGELS.dagverlies + "% van de start" : "";
      if (weg && r.sluit !== "kwijt") {
        Object.assign(r, { status: "sluit", sluit: "kwijt" });
        zeg(deze(r) + (meer(r) ? "" : " is") + " verloren: " + weg + ". Alles gaat dicht.");
      } else if (r.status === "loopt" && m.vermogen >= doelVan(r)) {
        Object.assign(r, { status: "sluit", sluit: "doel" });
        zeg("Doel van fase " + r.fase + " gehaald: vermogen " + nl(m.vermogen) + ". Alles gaat dicht.");
      }
    }
    if (r.status === "sluit" && !m.open) {
      if (r.sluit === "doel" && m.saldo < doelVan(r)) {
        Object.assign(r, { status: "loopt", sluit: null });
        zeg("Na het sluiten is het saldo " + nl(m.saldo) + ", net onder het doel. De fase loopt door.");
      } else if (r.sluit === "doel" && r.fase === 2) {
        r.status = "gehaald";
        zeg("Beide fases gehaald op dag " + dagNr(r, m.nu, klok) + (meer(r) ? " met challenge " + r.poging : "") + ". De ronde is klaar.");
      } else if (r.sluit === "doel") {
        const mist = Math.max(0, REGELS.handelsdagen - r.dagen.length);
        Object.assign(r, { status: "wacht", tot: klok.middernacht(m.nu + mist * REGELS.perDag * DAG, 1 + REGELS.nakijken), straks: { poging: r.poging, fase: 2 } });
        zeg("Fase 1 klaar met saldo " + nl(m.saldo) + ". Fase 2 begint " + moment(r.tot) + ": " + REGELS.nakijken + " dagen voor het nakijken" + (mist ? " en extra tijd, want er waren pas " + r.dagen.length + " van de " + REGELS.handelsdagen + " handelsdagen" : "") + ".");
      } else {
        const tot = klok.middernacht(m.nu, 1), { challenges, dagen } = vanSoort(r), nog = r.poging < challenges;
        if (nog && tot < r.begin + dagen * DAG) {
          Object.assign(r, { status: "wacht", tot, straks: { poging: r.poging + 1, fase: 1 } });
          zeg("Challenge " + (r.poging + 1) + " begint " + moment(tot) + ", weer bij fase 1.");
        } else {
          r.status = nog ? "tijd" : "kwijt";
          zeg(nog ? "De " + dagen + " dagen zijn voorbij, dus er komt geen nieuwe challenge. De ronde is klaar." : waarom(r));
        }
      }
    } else if (r.status === "wacht" && m.nu >= r.tot && !m.open && (Math.abs(m.dag) <= m.saldo * .001 || m.nu >= r.tot + 2 * UUR)) {
      // Het dagresultaat in MT5 moet eerst op nul staan. Anders telt het verlies van gisteren mee voor de nieuwe challenge.
      Object.assign(r, r.straks, { status: "loopt", start: m.saldo, vanaf: m.nu, basis: { dag: klok.dag(m.nu), geld: m.dag }, sluit: null, tot: null, straks: null, dagen: [], idee: {} });
      zeg(naam(r) + " begint met saldo " + nl(m.saldo) + ".");
    }
    return { ronde: r, regels, dicht: r.status !== "loopt" && m.open > 0 };
  }
  // Dag 1 is de dag waarop de ronde begon.
  const dagNr = (r, nu, klok = nederland) => Math.round((Date.parse(klok.dag(nu)) - Date.parse(klok.dag(r.begin))) / DAG) + 1;
  // Waarom er nu geen nieuwe orders komen. Leeg als het wel mag.
  const waarom = r => ({
    loopt: "",
    sluit: r.sluit === "kwijt" ? deze(r) + " is verloren. Eerst gaat alles dicht." : "Het doel van fase " + r.fase + " is gehaald. Eerst gaat alles dicht.",
    wacht: r.straks && (r.straks.fase === 2 ? "Fase 2" : "Challenge " + r.straks.poging) + " begint " + moment(r.tot) + ".",
    gehaald: "Beide fases zijn gehaald. De ronde is klaar.",
    kwijt: (meer(r) ? "Beide challenges zijn" : "De challenge is") + " verloren. De ronde is klaar.",
    tijd: "De " + REGELS.dagen + " dagen zijn voorbij. De ronde is klaar.",
  })[r.status];
  const regels = { REGELS, SOORT, KLAAR, nederland, begin, geldig, keten, ruimte, maat, stap, dagNr, waarom, doelVan, grensVan, vandaag };
  if (typeof module === "object" && module.exports) { module.exports = regels; return; }

  // ---- Kantoordeel: bewaart per rekening de lopende ronde en de laatste 10 uitslagen (document snelle-ronde) ----
  let storing = "";
  const vak = account => tvwSnelRondes[String(account)] || {}, bezig = () => tvwLive.session?.active || tvwLive.session?.wacht || tvwElders;
  const bewaar = (account, inhoud) => { tvwSnelRondes = { ...tvwSnelRondes, [String(account)]: inhoud }; return tvwDoc("snelle-ronde", tvwSnelRondes); };
  const lees = async () => { const d = await storeIO.read("snelle-ronde"); if (d && typeof d === "object" && !Array.isArray(d)) tvwSnelRondes = d; };
  const alleenSignalen = () => !!tvwLive.session?.active && !tvwLive.session.config.auto;
  const overzicht = async t => {
    const p = await tvwRequest("/tvw/portfolio", { signal: AbortSignal.timeout(4000) }).catch(() => null);
    if (!p?.live || !t?.ready || String(p.account) !== String(t.account) || p.binding !== t.binding || !(p.balance > 0)) throw Error("Nog geen vers overzicht van de rekening uit MT5. Probeer het over een paar seconden opnieuw.");
    return p;
  };
  // De demo-meter gaat vanzelf mee met de fase en het startsaldo van de ronde.
  const meterMee = async r => { try { await tvwBridge("meter-instellen", { account: r.account, start: nederland.dag(r.vanaf), saldo: r.start, fase: r.fase, tactiek: soortVan(r) }); return true; } catch { return false; } };

  // Dit bestand laadt voor de pagina, dus de onderdelen worden pas opgezocht als ze nodig zijn.
  const deelVan = (soort, naam) => (soort === "plus" ? tvwPlusParts : tvwSnelParts).includes(naam);
  // De tactiek die nu is aangevinkt of loopt.
  const gekozen = () => ((tvwLive.session?.active ? tvwLive.session : tvwLive).config?.strategies || []).some(tvwIsPlus) ? "plus" : "snel";

  // Waarom er nu geen nieuwe order mag. Een sessie met alleen signalen heeft geen ronde.
  function mag() {
    if (alleenSignalen()) return "";
    if (storing) return storing;
    const r = vak(tvwLive.session?.account).ronde;
    return r ? waarom(r) : "De ronde begint zodra je de sessie start.";
  }
  function maatNu(market, side, wil) {
    const r = vak(tvwLive.session?.account).ronde, vermogen = +tvwPortfolio?.equity;
    return alleenSignalen() || !r || !(vermogen > 0) ? { ruimte: Infinity, risico: wil } : maat(r, tvwKey(market) + ":" + side, Date.now(), vermogen, wil);
  }
  // Voor de lotgrootte: hoeveel % van het vermogen er bij dit idee nog bij mag.
  const vrij = (market, side) => maatNu(market, side, 0).ruimte;
  // Voor de setups: het gewicht dat nu mag, of de reden waarom er geen trade komt.
  function gewicht(market, side, weight) {
    const nee = mag();
    if (nee) return { reason: nee };
    if (tvwLive.session?.orders?.some(o => o.state === "queued" && o.market === market)) return { reason: "De vorige order op " + market + " is nog onderweg." };
    // 1.3 Plus: eerst de rem op het gesloten saldo (het filter zit al in basis), dan hoogstens 0,90%. De snelle versie heeft geen rem en vraagt nooit meer.
    const r = vak(tvwLive.session?.account).ronde, plus = soortVan(r) === "plus" && !alleenSignalen(), saldo = plus ? tvwLiveBalance() : 0;
    if (!Number.isFinite(saldo)) return { reason: "Het saldo uit MT5 ontbreekt, dus de rem kan niet rekenen." };
    const basis = tvwFundRiskNow(), rem = plus ? tvwFundBrakeFactor(saldo, r.start) : 1, wil = Math.min(tvwLotMax, basis * weight * rem), { risico, ruimte } = maatNu(market, side, wil);
    if (!(risico > 0)) return { reason: "Grens van " + REGELS.idee + "% per idee: voor " + market + (side === "LONG" ? " koop" : " verkoop") + " is nog " + nl(ruimte) + "% ruimte. Te weinig voor een trade van " + nl(wil) + "%." };
    return { weight: risico / basis, minder: risico < wil - 1e-9, rem };
  }
  // Bij Start sessie, na de controle op demo. Kijkt of het kan en geeft een functie terug die de ronde vastlegt zodra de sessie echt loopt.
  async function start(t, soort = "snel") {
    await lees();
    const p = await overzicht(t), v = vak(t.account), r = v.ronde;
    if (t.pending > 0 || p.positions.some(x => !deelVan(soort, x.strategy))) throw Error("Op deze demo staat nog een trade of order van een andere tactiek of van jezelf. " + (soort === "plus" ? "1.3 Plus" : "De snelle versie") + " is alleen getest als hij alleen op de rekening draait. Neem een aparte demo.");
    if (r && !geldig(r)) throw Error("De bewaarde stand van de ronde is onleesbaar. Klik op Nieuwe ronde beginnen.");
    if (r && soortVan(r) !== soort) throw Error("Op deze rekening staat nog een ronde van " + (soort === "plus" ? "de snelle versie" : "1.3 Plus") + ". Klik op Nieuwe ronde beginnen om die af te sluiten.");
    if (r && KLAAR.includes(r.status)) throw Error(waarom(r) + " Klik op Nieuwe ronde beginnen als je nog een keer wilt testen.");
    if (!r && p.positions.length) throw Error("Er staan nog trades van een eerdere ronde open. Sluit die eerst bij Trades.");
    return async () => {
      storing = "";
      if (r) return;
      const nieuw = begin({ account: t.account, nu: Date.now(), saldo: p.balance, dag: +t.dayPnl || 0, soort });
      if (await meterMee(nieuw)) nieuw.meter = nieuw.vanaf;
      await bewaar(t.account, { ...v, ronde: nieuw });
    };
  }
  // Elke ronde van de sessie, voor het beheer van de stops. Uitkomst: de reden als alles dicht moet, anders leeg.
  async function ronde(session, terminal, p) {
    const v = vak(session.account), oud = v.ronde;
    if (!geldig(oud)) { storing = "De stand van de ronde ontbreekt. Stop de sessie en start hem opnieuw."; return ""; }
    try {
      const posities = p.positions || [], uit = stap(oud, { nu: Date.now(), saldo: +p.balance, vermogen: +p.equity, dag: +terminal.dayPnl, open: posities.filter(x => deelVan(soortVan(oud), x.strategy)).length, posities, gesloten: p.closed || [] });
      const r = uit.ronde;
      if (r.status === "loopt" && r.meter !== r.vanaf && await meterMee(r)) r.meter = r.vanaf;
      if (JSON.stringify(r) !== JSON.stringify(oud)) await bewaar(session.account, { ...v, ronde: r });
      for (const x of uit.regels) tvwLog(session, vanSoort(r).naam + " · " + x);
      storing = "";
      return uit.dicht ? r.sluit === "kwijt" ? (meer(r) ? "challenge " + r.poging : "de challenge") + " is verloren" : r.sluit === "doel" ? "het doel van fase " + r.fase + " is gehaald" : "de ronde staat stil" : "";
    } catch (e) { storing = "De ronde kan nu niet verder: " + e.message; return ""; }
  }
  // De ronde afsluiten en bij de eerdere uitslagen zetten. Ook voor Opnieuw beginnen (opnieuw.js).
  const sluitAf = async account => {
    const { ronde: r, eerder = [] } = vak(account);
    if (r) await bewaar(account, { ronde: null, eerder: [...(geldig(r) ? [{ ...(r.soort ? { soort: r.soort } : {}), begin: r.begin, eind: Date.now(), status: r.status, poging: r.poging, fase: r.fase }] : []), ...eerder].slice(0, 10) });
  };
  async function nieuweRonde() {
    if (bezig()) throw Error("Stop eerst de sessie.");
    await lees();
    const t = await tvwReadTerminal(), p = await overzicht(t), r = vak(t.account).ronde;
    if (!r) return tvwRefresh("live");
    if (p.positions.some(x => deelVan(soortVan(r), x.strategy))) throw Error("Sluit eerst de open trades van " + (meer(r) ? "de snelle versie" : "1.3 Plus") + " bij Trades.");
    if (!window.confirm("Deze ronde afsluiten? Bij de volgende start begint " + (gekozen() === "plus" ? "fase 1" : "challenge 1") + " opnieuw. De uitslag blijft bewaard.")) return;
    await sluitAf(t.account);
    tvwRefresh("live");
  }
  const uitslag = x => (x.soort ? vanSoort(x).naam + " " : "") + ({ gehaald: "beide fases gehaald", kwijt: meer(x) ? "beide challenges verloren" : "challenge verloren", tijd: "90 dagen voorbij" }[x.status] || "zelf gestopt bij " + (meer(x) ? "challenge " + x.poging + ", " : "") + "fase " + x.fase);
  const dagen = r => dagNr(r, Date.now()) + (meer(r) ? " van " + vanSoort(r).dagen : "");
  // Voor Controle: een regel over de ronde op deze rekening.
  function kort(account) {
    const r = vak(account).ronde;
    if (!r) return { goed: true, tekst: "Nog niet begonnen. De ronde start met de sessie, met het saldo van dat moment." };
    if (!geldig(r)) return { goed: false, tekst: "De bewaarde stand is onleesbaar.", doe: "Klik bij Overzicht > Live op Nieuwe ronde beginnen." };
    if (KLAAR.includes(r.status)) return { goed: false, tekst: waarom(r), doe: "Klik bij Overzicht > Live op Nieuwe ronde beginnen als je nog een keer wilt testen." };
    return { goed: !storing, tekst: (meer(r) ? "Challenge " + r.poging + " van " + vanSoort(r).challenges + ", fase " : "Fase ") + r.fase + ", dag " + dagen(r) + ", startsaldo " + nl(r.start, 0) + ". " + (storing || waarom(r)) };
  }
  // Tegel bij Overzicht > Live met de stand van de ronde.
  function tegel() {
    const loopt = tvwLive.session?.active || tvwLive.session?.wacht, account = loopt ? tvwLive.session.account : tvwTerminal?.account, { ronde: r } = vak(account), eerder = (vak(account).eerder || []).filter(x => tvwTelt(x.eind));
    if (!tvwLocal || !r && !eerder.length && !tvwLive.config.strategies.some(x => tvwIsSnel(x) || tvwIsPlus(x))) return null;
    const oud = eerder.length ? node("p", { class: "small" }, "Eerdere rondes: " + eerder.map(x => nederland.dag(x.begin) + " " + uitslag(x)).join(" · ") + ".") : null;
    const opnieuw = bezig() ? null : node("div", { class: "tvw-toolbar" }, tvwButton("Nieuwe ronde beginnen", nieuweRonde)), kop = tekst => node("strong", {}, SOORT[r ? soortVan(r) : gekozen()].naam + " · " + tekst);
    if (!r) return node("section", { class: "tvw-tile stack" }, kop("nog geen ronde op deze rekening"), node("p", { class: "small" }, (gekozen() === "plus" ? "Fase" : "Challenge") + " 1 begint zodra je de sessie start. Het saldo van dat moment is het startsaldo."), oud);
    if (!geldig(r)) return node("section", { class: "tvw-tile stack" }, kop("stand onleesbaar"), oud, opnieuw);
    const p = tvwPortfolio?.live !== false && String(tvwPortfolio?.account) === r.account ? tvwPortfolio : null, eq = +p?.equity, geld = n => nl(n, 0) + (p?.currency ? " " + p.currency : "");
    const pct = n => nl(n / r.start * 100) + "%", dag = String(tvwTerminal?.account) === r.account ? vandaag(r, Date.now(), +tvwTerminal.dayPnl) : NaN, rij = [];
    if (!KLAAR.includes(r.status)) rij.push(["Dag", dagen(r)], ["Startsaldo van deze fase", geld(r.start)]);
    if (r.status === "loopt") {
      if (eq > 0) rij.push(["Vermogen nu", geld(eq) + " (" + (eq >= r.start ? "+" : "") + pct(eq - r.start) + ")"], ["Doel", geld(doelVan(r)) + ", nog " + pct(Math.max(0, doelVan(r) - eq))], ["Verliesgrens", geld(grensVan(r)) + ", nog " + pct(Math.max(0, eq - grensVan(r)))]);
      if (Number.isFinite(dag)) rij.push(["Vandaag", (dag >= 0 ? "+" : "") + pct(dag) + " (grens -" + REGELS.dagverlies + "%)"]);
      if (!meer(r) && p?.balance > 0) { const rem = tvwFundBrakeFactor(+p.balance, r.start); rij.push(["Rem", rem < 1 ? "×" + nl(rem) + ", saldo " + pct(r.start - p.balance) + " onder de start" : "uit"]); }
      rij.push(["Handelsdagen", r.dagen.length + (r.dagen.length < REGELS.handelsdagen ? " van minstens " + REGELS.handelsdagen : "")]);
      for (const idee of Object.keys(r.idee)) { const [m, s] = idee.split(":"); rij.push([({ XAUUSD: "Goud", BTCUSD: "Bitcoin" }[m] || m) + (s === "LONG" ? " koop" : " verkoop"), "nog " + pct(Math.max(0, ruimte(r, idee, Date.now()))) + " ruimte (grens " + REGELS.idee + "%)"]); }
    }
    const uitleg = (storing || waarom(r)) + (KLAAR.includes(r.status) && bezig() ? " Stop de sessie als je een nieuwe ronde wilt beginnen." : "");
    return node("section", { class: "tvw-tile stack" }, kop((meer(r) ? "challenge " + r.poging + " van " + vanSoort(r).challenges + " · " : "") + "fase " + r.fase), uitleg ? node("p", {}, uitleg) : null,
      rij.length ? node("div", { class: "tvw-grid" }, ...rij.map(([wat, x]) => node("div", {}, node("small", {}, wat), node("div", {}, x)))) : null,
      node("details", {}, node("summary", {}, "Logboek van de ronde"), ...r.log.slice(0, 15).map(x => node("p", { class: "small" }, moment(x.at) + " · " + x.tekst))), oud, opnieuw);
  }
  wereld.tvwSnel = { ...regels, mag, vrij, gewicht, start, ronde, kort, tegel, sluitAf };
})(globalThis);
