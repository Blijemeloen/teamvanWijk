// De ronde van vier tactieken, alleen voor een demo-, challenge- of funded-rekening (MT5 noemt die alle drie demo):
// - de snelle versie (V27.49): hoogstens 2 challenges na elkaar, allebei met hetzelfde vaste risico;
// - 1.3 Plus (V27.51): 1 challenge zonder tijdslimiet, met de rem en het filter van 1.3 (onderzoek ronde 117);
// - Challenge halen (V27.53): 1.3 Plus zonder rem in fase 2 (onderzoek ronde 137, H8). Doet een fase en stopt dan, want FTMO geeft voor fase 2 een nieuwe rekening;
// - Funded houden (V27.53): tactiek 1.0 met rem en filter, zonder doel, dicht in het weekend, op feestdagen en rond groot dollarnieuws (ronde 136, gelijk aan TVW-Plus 1.20).
// V27.54 (ronde 154): Challenge halen opent geen goudtrade vlak voor een sluiting of rond groot dollarnieuws, want dat verbiedt FTMO. Op een Swing-rekening laat Funded houden alles open en geldt dezelfde regel.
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
  const SOORT = { snel: { naam: "Snelle versie", noem: "de snelle versie", challenges: REGELS.challenges, dagen: REGELS.dagen }, plus: { naam: "1.3 Plus", noem: "1.3 Plus", challenges: 1, dagen: Infinity },
    halen: { naam: "Challenge halen", noem: "Challenge halen", challenges: 1, dagen: Infinity, zelf: true }, funded: { naam: "Funded houden", noem: "Funded houden", challenges: 1, dagen: Infinity, zelf: true, geenDoel: true } };
  // Staat fase 1 na zoveel dagen nog onder de start, dan is het tijd voor een nieuwe challenge. Bij uitbetalen blijft de buffer staan.
  const NIEUW = { dagen: 60, hoogstens: 3 }, UITBUFFER = 3, MATEN = [10000, 25000, 50000, 100000, 200000];
  const soortVan = r => Object.hasOwn(SOORT, r?.soort || "") ? r.soort : "snel", vanSoort = r => SOORT[soortVan(r)], meer = r => vanSoort(r).challenges > 1;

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
  const doelVan = r => vanSoort(r).geenDoel ? Infinity : Math.ceil(r.start * (100 + REGELS.doel[r.fase]) - 1e-6) / 100, grensVan = r => Math.round(r.start * (100 - REGELS.verlies)) / 100;
  const naam = r => vanSoort(r).geenDoel ? "Funded" : meer(r) ? "Challenge " + r.poging + ", fase " + r.fase : "Fase " + r.fase, deze = r => vanSoort(r).geenDoel ? "De funded-rekening" : meer(r) ? "Challenge " + r.poging : "De challenge";
  // De rem hoort bij het gesloten saldo. De snelle versie heeft er geen, en Challenge halen in fase 2 ook niet.
  const metRem = r => soortVan(r) !== "snel" && !(soortVan(r) === "halen" && r.fase === 2);
  const tijdVoorNieuw = (r, vermogen, nu, klok = nederland) => soortVan(r) === "halen" && r.fase === 1 && r.status === "loopt" && vermogen < r.start && dagNr(r, nu, klok) > NIEUW.dagen;
  // Welk startsaldo hoort bij deze rekening? Dicht bij een rekeninggrootte van FTMO: die. Anders het saldo zelf.
  const maatVan = saldo => MATEN.find(m => Math.abs(saldo / m - 1) < .1) || saldo;

  // dag = dagresultaat dat al op de rekening stond bij het begin. Dat hoort niet bij deze challenge en gaat die dag van het dagverlies af (basis).
  function begin({ account, nu, saldo, dag = 0, soort = "snel", fase = 1, swing = false }, klok = nederland) {
    if (!/^\d{1,20}$/.test(String(account)) || !(nu > 0) || !(saldo > 0) || !Number.isFinite(dag) || ![1, 2].includes(fase)) throw Error("Rekening, saldo of dagresultaat ontbreekt.");
    const r = { v: 1, ...(soort === "snel" ? {} : { soort }), ...(soort === "funded" && swing === true ? { swing: true } : {}), account: String(account), begin: nu, poging: 1, fase, start: saldo, vanaf: nu, basis: { dag: klok.dag(nu), geld: dag }, status: "loopt", sluit: null, tot: null, straks: null, dagen: [], idee: {}, log: [] };
    r.log.push({ at: nu, tekst: naam(r) + " begint met " + (vanSoort(r).zelf ? "startsaldo " : "saldo ") + nl(saldo) + "." });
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
      } else if (r.sluit === "doel" && vanSoort(r).zelf) {
        r.status = "gehaald";
        zeg("Klaar op dag " + dagNr(r, m.nu, klok) + " met saldo " + nl(m.saldo) + ". " + waarom(r));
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
  // Challenge halen: FTMO geeft na elke fase een nieuwe rekening. Bij minder dan 4 handelsdagen telt de fase nog niet.
  const gehaald = r => {
    const mist = REGELS.handelsdagen - r.dagen.length;
    return "Fase " + r.fase + " is gehaald. " + (mist > 0 ? "Let op: FTMO vraagt " + REGELS.handelsdagen + " handelsdagen en je hebt er " + r.dagen.length + ". Open op " + mist + (mist > 1 ? " andere dagen" : " andere dag") + " zelf in MetaTrader een trade van 0,01 lot goud en sluit die meteen weer. " : "") +
      (r.fase === 1 ? "Krijg je van FTMO de rekening voor fase 2? Log daar in MetaTrader op in, kies hier Fase 2 en start meteen." : "De challenge is binnen. Krijg je je funded-rekening? Log daar in MetaTrader op in en kies hier Funded houden.");
  };
  // Waarom er nu geen nieuwe orders komen. Leeg als het wel mag.
  const waarom = r => ({
    loopt: "",
    sluit: r.sluit === "kwijt" ? deze(r) + " is verloren. Eerst gaat alles dicht." : "Het doel van fase " + r.fase + " is gehaald. Eerst gaat alles dicht.",
    wacht: r.straks && (r.straks.fase === 2 ? "Fase 2" : "Challenge " + r.straks.poging) + " begint " + moment(r.tot) + ".",
    gehaald: vanSoort(r).zelf ? gehaald(r) : "Beide fases zijn gehaald. De ronde is klaar.",
    kwijt: soortVan(r) === "funded" ? "De funded-rekening is verloren. Het kantoor handelt hier niet meer." : soortVan(r) === "halen" ? "De challenge is verloren. Je kunt een nieuwe kopen, met hoogstens " + NIEUW.hoogstens + " in een half jaar. Log daar in en begin weer met Fase 1." : (meer(r) ? "Beide challenges zijn" : "De challenge is") + " verloren. De ronde is klaar.",
    tijd: "De " + REGELS.dagen + " dagen zijn voorbij. De ronde is klaar.",
  })[r.status];

  // ---- Funded houden: wanneer een markt dicht moet (gelijk aan MoetDicht in TVW-Plus.mq5) ----
  // Tijden zijn servertijd: New York + 7 uur, als milliseconden sinds 1970. d = dagnummer.
  const inNY = new Intl.DateTimeFormat("sv-SE", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit" });
  const server = t => Date.parse(inNY.format(t).replace(" ", "T") + "Z") + 7 * UUR;
  const dagen1970 = (y, m, d) => Date.UTC(y, m - 1, d) / DAG, weekdag = d => (d + 4) % 7, nde = (y, m, w, n) => { const e = dagen1970(y, m, 1); return e + (w - weekdag(e) + 7) % 7 + 7 * (n - 1); };
  // Een feestdag in het weekend telt op vrijdag of maandag.
  const feestdag = (y, m, d) => { const e = dagen1970(y, m, d), w = weekdag(e); return w === 6 ? e - 1 : w === 0 ? e + 1 : e; };
  function goedeVrijdag(y) {
    const h = Math.floor, a = y % 19, b = h(y / 100), c = y % 100, d = (19 * a + b - h(b / 4) - h((b - h((b + 8) / 25) + 1) / 3) + 15) % 30, e = (32 + 2 * (b % 4) + 2 * h(c / 4) - d - c % 4) % 7, m = h((a + 11 * d + 22 * e) / 451), p = d + e - 7 * m + 114;
    return dagen1970(y, h(p / 31), p % 31 + 1) - 2;
  }
  const goudVrij = d => { const y = new Date(d * DAG).getUTCFullYear(); return [0, 6].includes(weekdag(d)) || d === goedeVrijdag(y) || d === feestdag(y, 12, 25) || d === dagen1970(y, 1, 1) || d === dagen1970(y, 1, 2) && feestdag(y, 1, 1) === d; };
  // Tot deze minuut mag goud open staan: 0 = dichte dag, 19:00 = korte dag, 23:30 = morgen dicht, 1440 = gewone dag.
  function goudTot(d) {
    if (goudVrij(d)) return 0;
    const y = new Date(d * DAG).getUTCFullYear(), dank = nde(y, 11, 4, 4);
    return [nde(y, 1, 1, 3), nde(y, 2, 1, 3), nde(y, 6, 1, 1) - 7, feestdag(y, 6, 19), feestdag(y, 7, 4), nde(y, 9, 1, 1), dank, dank + 1, dagen1970(y, 12, 24)].includes(d) ? 1140 : goudVrij(d + 1) ? 1410 : 1440;
  }
  // Dollarnieuws waarbij FTMO op funded niets in goud toestaat: banen en loon, inflatie, bbp, rente en notulen. Namen zoals in de kalender van het kantoor.
  const GROOT = /^(Non-Farm Employment|Unemployment Rate|Average Hourly Earnings|(Core )?CPI\b|((Advance|Prelim|Final|Revised) )?GDP\b|Federal Funds Rate|FOMC (Statement|Meeting Minutes))/i;
  // Terugval zonder kalender: de tijden waarop dat nieuws kan komen, 8:30 en 14:00 in New York.
  function nieuwstijd(st) {
    const x = new Date(st), d = Math.floor(st / DAG), s = st % DAG / 1000, m = x.getUTCMonth() + 1, g = x.getUTCDate(), w = weekdag(d);
    if (w === 0 || w === 6) return false;
    if (s >= 55500 && s < 55980) return g >= (m === 2 || m > 10 ? 19 : 25) || g > 9 && g < 16 || g < 10 && w === 5 || m === 7 && g < 4;
    return s >= 75300 && s < 75780 && (w === 3 || m > 10 || m === 1 && g < 9);
  }
  // Leeg = de markt mag open zijn. kalender = {at, events:[{time,country,title}]} van het kantoor.
  function dicht(market, nu, kalender) {
    const st = server(nu), d = Math.floor(st / DAG), min = st % DAG / 6e4, w = weekdag(d);
    if (market === "BTCUSD") return w === 0 || w === 6 || w === 5 && min >= 1410 ? "het weekend" : "";
    if (min >= goudTot(d)) return w === 0 || w >= 5 ? "het weekend" : "een feestdag";
    return nieuws(nu, kalender);
  }
  // Groot dollarnieuws op dit moment? Leeg = nee.
  function nieuws(nu, kalender) {
    const st = server(nu), lijst = kalender?.events || [];
    if (!(nu - kalender?.at <= 3.5 * UUR) && !lijst.some(e => e.time > nu)) return nieuwstijd(st) ? "mogelijk groot dollarnieuws" : "";
    const e = lijst.find(e => e.country === "USD" && GROOT.test(e.title) && nu >= e.time - 3e5 && nu < e.time + 18e4);
    return e ? "groot dollarnieuws (" + e.title + ")" : "";
  }
  // Mag er nu een nieuwe trade in deze markt? Leeg = ja. FTMO verbiedt instappen in de laatste twee uur voor een sluiting van twee uur of langer, en rond groot nieuws (GAP=2 in onderzoek/losse-robot/proef.cjs).
  // Goud sluit 20 minuten na goudTot, dus twee uur ervoor is goudTot min 100 minuten: vrijdag vanaf 14.50 uur in New York. Bitcoin handelt door.
  function geenInstap(market, nu, kalender) {
    if (market !== "XAUUSD") return "";
    const st = server(nu), tot = goudTot(Math.floor(st / DAG));
    return tot < 1440 && st % DAG / 6e4 >= tot - 100 ? "goud binnen twee uur dichtgaat of al dicht is" : (x => x && "er " + x + " is")(nieuws(nu, kalender));
  }
  const regels = { REGELS, SOORT, KLAAR, NIEUW, UITBUFFER, metRem, tijdVoorNieuw, maatVan, server, goudTot, dicht, geenInstap, nederland, begin, geldig, keten, ruimte, maat, stap, dagNr, waarom, doelVan, grensVan, vandaag };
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
  const deelVan = (soort, naam) => ({ snel: tvwSnelParts, plus: tvwPlusParts, halen: tvwHaalParts, funded: tvwHoudParts })[soort].includes(naam);
  // De tactiek die nu is aangevinkt of loopt.
  const gekozen = () => { const s = (tvwLive.session?.active ? tvwLive.session : tvwLive).config?.strategies || []; return s.some(tvwIsHaal) ? "halen" : s.some(tvwIsHoud) ? "funded" : s.some(tvwIsPlus) ? "plus" : "snel"; };
  // Funded houden: waarom deze markt nu dicht moet zijn. Leeg bij de andere tactieken.
  const swing = () => !!vak(tvwLive.session?.account).ronde?.swing;
  const pauze = market => tvwFundHoud && !swing() ? dicht(tvwKey(market), Date.now(), tvwCalendar) : "";
  // Challenge halen, en Funded houden op Swing: waarom er nu geen nieuwe trade in deze markt mag.
  const wachtNog = market => tvwFundHaal || tvwFundHoud && swing() ? geenInstap(tvwKey(market), Date.now(), tvwCalendar) : "";
  const startsaldo = () => vak(tvwLive.session?.account).ronde?.start;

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
    const rust = pauze(market);
    if (rust) return { reason: "Funded houden: " + market + " blijft dicht door " + rust + "." };
    const later = wachtNog(market);
    if (later) return { reason: (tvwFundHaal ? "Challenge halen" : "Funded houden") + ": geen nieuwe trade in " + market + ", omdat " + later + ". Dat mag niet van FTMO. Open trades lopen door." };
    if (tvwLive.session?.orders?.some(o => o.state === "queued" && o.market === market)) return { reason: "De vorige order op " + market + " is nog onderweg." };
    // Eerst de rem op het gesloten saldo (het filter zit al in basis), dan hoogstens 0,90%. De snelle versie heeft geen rem en vraagt nooit meer.
    const r = vak(tvwLive.session?.account).ronde, plus = !!r && metRem(r) && !alleenSignalen(), saldo = plus ? tvwLiveBalance() : 0;
    if (!Number.isFinite(saldo)) return { reason: "Het saldo uit MT5 ontbreekt, dus de rem kan niet rekenen." };
    const basis = tvwFundRiskNow(), rem = plus ? tvwFundBrakeFactor(saldo, r.start) : 1, wil = Math.min(tvwLotMax, basis * weight * rem), { risico, ruimte } = maatNu(market, side, wil);
    if (!(risico > 0)) return { reason: "Grens van " + REGELS.idee + "% per idee: voor " + market + (side === "LONG" ? " koop" : " verkoop") + " is nog " + nl(ruimte) + "% ruimte. Te weinig voor een trade van " + nl(wil) + "%." };
    return { weight: risico / basis, minder: risico < wil - 1e-9, rem };
  }
  // Wat bij Challenge halen en Funded houden op het scherm is ingevuld. Het hoort bij een rekening: op een andere rekening kies je opnieuw.
  const antwoord = (account, saldo) => { const k = tvwLive.config.rekening, van = k && k.account === String(account) ? k : {}; return { account: String(account), fase: [1, 2].includes(van.fase) ? van.fase : 0, start: van.start === undefined ? maatVan(saldo) : van.start, swing: van.swing === true }; };
  // Bij Start sessie, na de controle op demo. Kijkt of het kan en geeft een functie terug die de ronde vastlegt zodra de sessie echt loopt.
  async function start(t, soort = "snel") {
    await lees();
    const p = await overzicht(t), v = vak(t.account), r = v.ronde;
    if (t.pending > 0 || p.positions.some(x => !deelVan(soort, x.strategy))) throw Error((SOORT[soort].zelf ? "Op deze rekening" : "Op deze demo") + " staat nog een trade of order van een andere tactiek of van jezelf. " + (soort === "snel" ? "De snelle versie" : SOORT[soort].naam) + " is alleen getest als hij alleen op de rekening draait. " + (SOORT[soort].zelf ? "Sluit die eerst." : "Neem een aparte demo."));
    if (r && !geldig(r)) throw Error("De bewaarde stand van de ronde is onleesbaar. Klik op Nieuwe ronde beginnen.");
    if (r && soortVan(r) !== soort) throw Error("Op deze rekening staat nog een ronde van " + vanSoort(r).noem + ". Klik op Nieuwe ronde beginnen om die af te sluiten.");
    if (r && KLAAR.includes(r.status)) throw Error(waarom(r) + " Klik op Nieuwe ronde beginnen als je nog een keer wilt testen.");
    if (!r && p.positions.length) throw Error("Er staan nog trades van een eerdere ronde open. Sluit die eerst bij Trades.");
    const zelf = SOORT[soort].zelf, k = zelf && !r ? antwoord(t.account, p.balance) : null;
    if (k && soort === "halen" && !k.fase) throw Error("Kies eerst of deze rekening voor fase 1 of fase 2 is.");
    if (k && !(k.start >= 1 && k.start <= 1e9)) throw Error("Vul het startsaldo van deze rekening in.");
    if (k && !(p.balance > k.start * (1 - REGELS.verlies / 100))) throw Error("Het saldo is " + nl(p.balance) + ". Dat is 10% of meer onder het startsaldo van " + nl(k.start) + ". Controleer het startsaldo.");
    if (k && soort === "halen" && p.balance >= k.start * (1 + REGELS.doel[k.fase] / 100)) throw Error("Het saldo is " + nl(p.balance) + ". Dat is al boven het doel van fase " + k.fase + ". Controleer de fase en het startsaldo.");
    return async () => {
      storing = "";
      if (r) return;
      const nieuw = begin({ account: t.account, nu: Date.now(), saldo: k ? k.start : p.balance, dag: +t.dayPnl || 0, soort, fase: k && soort === "halen" ? k.fase : 1, swing: !!k?.swing });
      // De demo-meter kent de twee nieuwe tactieken niet.
      if (!zelf && await meterMee(nieuw)) nieuw.meter = nieuw.vanaf;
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
      if (!vanSoort(r).zelf && r.status === "loopt" && r.meter !== r.vanaf && await meterMee(r)) r.meter = r.vanaf;
      if (JSON.stringify(r) !== JSON.stringify(oud)) await bewaar(session.account, { ...v, ronde: r });
      for (const x of uit.regels) tvwLog(session, vanSoort(r).naam + " · " + x);
      if (tijdVoorNieuw(r, +p.equity, Date.now()) && session.nieuwGemeld !== nederland.dag(Date.now())) { session.nieuwGemeld = nederland.dag(Date.now()); tvwLog(session, "Challenge halen · " + nieuwTekst(r)); }
      storing = "";
      return uit.dicht ? r.sluit === "kwijt" ? (meer(r) ? "challenge " + r.poging : soortVan(r) === "funded" ? "de funded-rekening" : "de challenge") + " is verloren" : r.sluit === "doel" ? "het doel van fase " + r.fase + " is gehaald" : "de ronde staat stil" : "";
    } catch (e) { storing = "De ronde kan nu niet verder: " + e.message; return ""; }
  }
  const nieuwTekst = r => "Tijd voor een nieuwe challenge: fase 1 loopt " + dagNr(r, Date.now()) + " dagen en staat onder de start. Stop de sessie, sluit alles, koop een nieuwe en begin met Fase 1. Is dit al je derde? Laat hem dan gewoon lopen. Vaker mag niet van FTMO.";
  // De ronde afsluiten en bij de eerdere uitslagen zetten. Ook voor Opnieuw beginnen (opnieuw.js).
  const sluitAf = async account => {
    const { ronde: r, eerder = [] } = vak(account);
    // De volgende keer kies je de fase en het startsaldo opnieuw.
    if (tvwLive.config?.rekening) { delete tvwLive.config.rekening; await tvwDoc("live", tvwLive); }
    if (r) await bewaar(account, { ronde: null, eerder: [...(geldig(r) ? [{ ...(r.soort ? { soort: r.soort } : {}), begin: r.begin, eind: Date.now(), status: r.status, poging: r.poging, fase: r.fase }] : []), ...eerder].slice(0, 10) });
  };
  async function nieuweRonde() {
    if (bezig()) throw Error("Stop eerst de sessie.");
    await lees();
    const t = await tvwReadTerminal(), p = await overzicht(t), r = vak(t.account).ronde;
    if (!r) return tvwRefresh("live");
    if (p.positions.some(x => deelVan(soortVan(r), x.strategy))) throw Error("Sluit eerst de open trades van " + vanSoort(r).noem + " bij Trades.");
    if (!window.confirm("Deze ronde afsluiten? " + (SOORT[gekozen()].zelf ? "Bij de volgende start vul je de rekening opnieuw in." : "Bij de volgende start begint " + (gekozen() === "plus" ? "fase 1" : "challenge 1") + " opnieuw.") + " De uitslag blijft bewaard.")) return;
    await sluitAf(t.account);
    tvwRefresh("live");
  }
  const uitslag = x => (x.soort ? vanSoort(x).naam + " " : "") + (soortVan(x) === "funded" ? { kwijt: "rekening verloren" }[x.status] || "zelf gestopt" : { gehaald: vanSoort(x).zelf ? "fase " + x.fase + " gehaald" : "beide fases gehaald", kwijt: meer(x) ? "beide challenges verloren" : "challenge verloren", tijd: "90 dagen voorbij" }[x.status] || "zelf gestopt bij " + (meer(x) ? "challenge " + x.poging + ", " : "") + "fase " + x.fase);
  const dagen = r => dagNr(r, Date.now()) + (meer(r) ? " van " + vanSoort(r).dagen : "");
  // Voor Controle: een regel over de ronde op deze rekening.
  function kort(account) {
    const r = vak(account).ronde;
    if (!r) return { goed: true, tekst: "Nog niet begonnen. De ronde start met de sessie" + (SOORT[gekozen()].zelf ? "." : ", met het saldo van dat moment.") };
    if (!geldig(r)) return { goed: false, tekst: "De bewaarde stand is onleesbaar.", doe: "Klik bij Overzicht > Live op Nieuwe ronde beginnen." };
    if (KLAAR.includes(r.status)) return { goed: false, tekst: waarom(r), doe: "Klik bij Overzicht > Live op Nieuwe ronde beginnen als je nog een keer wilt testen." };
    return { goed: !storing, tekst: (soortVan(r) === "funded" ? "Funded" : (meer(r) ? "Challenge " + r.poging + " van " + vanSoort(r).challenges + ", fase " : "Fase ") + r.fase) + ", dag " + dagen(r) + ", startsaldo " + nl(r.start, 0) + ". " + (storing || waarom(r)) };
  }
  // Challenge halen en Funded houden: voor de eerste start op een rekening alleen de fase en het startsaldo.
  function vragen() {
    const soort = gekozen(), t = tvwTerminal;
    if (!tvwLocal || !SOORT[soort].zelf || bezig() || vak(t?.account).ronde) return null;
    if (!t?.ready) return node("p", { class: "small" }, "Log in MetaTrader in op je " + (soort === "halen" ? "challenge" : "funded-rekening") + ". Daarna vul je hier " + (soort === "halen" ? "de fase" : "het startsaldo") + " in.");
    const k = antwoord(t.account, tvwLiveBalance()), zet = x => { tvwLive.config.rekening = { ...antwoord(t.account, tvwLiveBalance()), ...x }; tvwDoc("live", tvwLive); };
    const fase = node("select", { onchange: e => zet({ fase: +e.target.value }) }, option("0", "Kies…"), option("1", "Fase 1 (Challenge, +10%)"), option("2", "Fase 2 (Verification, +5%)"));
    fase.value = String(k.fase);
    const saldo = node("input", { type: "number", min: 1, step: "any", value: Number.isFinite(k.start) ? k.start : "", onchange: e => zet({ start: Math.round(e.target.valueAsNumber * 100) / 100 || 0 }) });
    const type = node("select", { onchange: e => zet({ swing: e.target.value === "swing" }) }, option("standard", "Standard (dicht in het weekend en rond nieuws)"), option("swing", "Swing (alles blijft open)"));
    type.value = k.swing ? "swing" : "standard";
    return node("div", { class: "stack", "data-vragen": soort }, node("div", { class: "tvw-grid" }, soort === "halen" ? field("Welke fase is rekening " + t.account + "?", fase) : null, field("Startsaldo (de grootte die je kocht)", saldo), soort === "funded" ? field("Welk rekeningtype kocht je bij FTMO?", type) : null),
      soort === "funded" ? node("p", { class: "small" }, "Kies alleen Swing als dat bij FTMO bij je rekening staat. Op Standard mag je in het weekend niets open houden. Geldt bij jouw Swing een dagverlies van 3%? Start dan niet, want het kantoor rekent met 5%.") : null);
  }
  // Tegel bij Overzicht > Live met de stand van de ronde.
  function tegel() {
    const loopt = tvwLive.session?.active || tvwLive.session?.wacht, account = loopt ? tvwLive.session.account : tvwTerminal?.account, { ronde: r } = vak(account), eerder = (vak(account).eerder || []).filter(x => tvwTelt(x.eind));
    if (!tvwLocal || !r && !eerder.length && !tvwLive.config.strategies.some(x => tvwIsSnel(x) || tvwIsPlus(x))) return null;
    if (!r && !eerder.length && SOORT[gekozen()].zelf) return null;
    const oud = eerder.length ? node("p", { class: "small" }, "Eerdere rondes: " + eerder.map(x => nederland.dag(x.begin) + " " + uitslag(x)).join(" · ") + ".") : null;
    const opnieuw = bezig() ? null : node("div", { class: "tvw-toolbar" }, tvwButton("Nieuwe ronde beginnen", nieuweRonde)), kop = tekst => node("strong", {}, SOORT[r ? soortVan(r) : gekozen()].naam + " · " + tekst);
    if (!r) return node("section", { class: "tvw-tile stack" }, kop("nog geen ronde op deze rekening"), node("p", { class: "small" }, SOORT[gekozen()].zelf ? "Hij begint zodra je de sessie start." : (gekozen() === "plus" ? "Fase" : "Challenge") + " 1 begint zodra je de sessie start. Het saldo van dat moment is het startsaldo."), oud);
    if (!geldig(r)) return node("section", { class: "tvw-tile stack" }, kop("stand onleesbaar"), oud, opnieuw);
    const p = tvwPortfolio?.live !== false && String(tvwPortfolio?.account) === r.account ? tvwPortfolio : null, eq = +p?.equity, geld = n => nl(n, 0) + (p?.currency ? " " + p.currency : "");
    const pct = n => nl(n / r.start * 100) + "%", dag = String(tvwTerminal?.account) === r.account ? vandaag(r, Date.now(), +tvwTerminal.dayPnl) : NaN, rij = [];
    if (!KLAAR.includes(r.status)) rij.push(["Dag", dagen(r)], [soortVan(r) === "funded" ? "Startsaldo" : "Startsaldo van deze fase", geld(r.start)]);
    if (r.status === "loopt") {
      if (eq > 0) rij.push(["Vermogen nu", geld(eq) + " (" + (eq >= r.start ? "+" : "") + pct(eq - r.start) + ")"], ...(vanSoort(r).geenDoel ? [] : [["Doel", geld(doelVan(r)) + ", nog " + pct(Math.max(0, doelVan(r) - eq))]]), ["Verliesgrens", geld(grensVan(r)) + ", nog " + pct(Math.max(0, eq - grensVan(r)))]);
      if (Number.isFinite(dag)) rij.push(["Vandaag", (dag >= 0 ? "+" : "") + pct(dag) + " (grens -" + REGELS.dagverlies + "%)"]);
      if (!meer(r) && !metRem(r)) rij.push(["Rem", "uit in fase 2"]);
      else if (!meer(r) && p?.balance > 0) { const rem = tvwFundBrakeFactor(+p.balance, r.start); rij.push(["Rem", rem < 1 ? "×" + nl(rem) + ", saldo " + pct(r.start - p.balance) + " onder de start" : "uit"]); }
      const later = ["halen", "funded"].includes(soortVan(r)) && (soortVan(r) === "halen" || r.swing) ? geenInstap("XAUUSD", Date.now(), tvwCalendar) : "";
      if (later) rij.push(["Goud", "nu geen nieuwe trade, omdat " + later]);
      if (vanSoort(r).geenDoel) {
        rij.push(["Rekeningtype", r.swing ? "Swing" : "Standard"]);
        const los = p?.balance - r.start * (1 + UITBUFFER / 100), nu = ["XAUUSD", "BTCUSD"].map(m => [m === "XAUUSD" ? "Goud" : "Bitcoin", r.swing ? "" : dicht(m, Date.now(), tvwCalendar)]).filter(x => x[1]);
        if (p?.balance > 0) rij.push(["Uitbetalen", los >= 1 ? geld(Math.floor(los)) + " kan eruit. Doe het in het weekend, hoogstens elke 14 dagen" : "nog niet, laat 3% boven de start staan"]);
        if (nu.length) rij.push(["Nu dicht", nu.map(x => x[0] + " door " + x[1]).join(", ")]);
      } else rij.push(["Handelsdagen", r.dagen.length + (r.dagen.length < REGELS.handelsdagen ? " van minstens " + REGELS.handelsdagen : "")]);
      for (const idee of Object.keys(r.idee)) { const [m, s] = idee.split(":"); rij.push([({ XAUUSD: "Goud", BTCUSD: "Bitcoin" }[m] || m) + (s === "LONG" ? " koop" : " verkoop"), "nog " + pct(Math.max(0, ruimte(r, idee, Date.now()))) + " ruimte (grens " + REGELS.idee + "%)"]); }
    }
    const nieuw = tijdVoorNieuw(r, eq, Date.now()) ? nieuwTekst(r) : "", uitleg = (storing || nieuw || waarom(r)) + (KLAAR.includes(r.status) && bezig() ? vanSoort(r).zelf ? " Stop eerst deze sessie." : " Stop de sessie als je een nieuwe ronde wilt beginnen." : "");
    return node("section", { class: "tvw-tile stack" }, kop(soortVan(r) === "funded" ? "rekening " + r.account : (meer(r) ? "challenge " + r.poging + " van " + vanSoort(r).challenges + " · " : "") + "fase " + r.fase), uitleg ? node("p", {}, uitleg) : null,
      rij.length ? node("div", { class: "tvw-grid" }, ...rij.map(([wat, x]) => node("div", {}, node("small", {}, wat), node("div", {}, x)))) : null,
      node("details", {}, node("summary", {}, "Logboek van de ronde"), ...r.log.slice(0, 15).map(x => node("p", { class: "small" }, moment(x.at) + " · " + x.tekst))), oud, opnieuw);
  }
  wereld.tvwSnel = { ...regels, mag, vrij, gewicht, start, ronde, kort, tegel, sluitAf, pauze, startsaldo, vragen };
})(globalThis);
