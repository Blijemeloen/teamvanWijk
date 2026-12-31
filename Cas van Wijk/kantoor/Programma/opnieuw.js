// Opnieuw beginnen (V27.51): Funded, de ronde en de demo-meter terug naar het begin, en als je wilt ook de geschiedenis.
// De geschiedenis wordt niet gewist. Alles wat dicht ging voor tvwOpnieuw.vanaf telt niet meer mee, daarom is het terug te halen.
// In MetaTrader verandert niets. Het team, het brein, je instellingen en de EA TVW-ORB blijven zoals ze zijn.
(() => {
  "use strict";
  const allesNieuw = () => { ["funded", "results", "live"].forEach(tab => tvwRefresh(tab)); tvwPortfolioUpdate(); };
  const bewaar = async (naam, inhoud) => { if (!await tvwDoc(naam, inhoud)) throw Error("Bewaren is niet gelukt. Probeer het nog een keer."); };

  // De rekening die nu in MT5 open staat. Alles moet stil en leeg zijn, anders tellen oude trades mee voor de nieuwe start.
  async function rekening() {
    if (!tvwLocal) throw Error("Dit kan alleen in de Windows-versie van het kantoor.");
    if (tvwLive.session?.active || tvwLive.session?.wacht || tvwElders || await tvwSlotElsewhere()) throw Error("Stop eerst de sessie bij Overzicht > Live.");
    const t = await tvwReadTerminal(), p = await tvwRequest("/tvw/portfolio", { signal: AbortSignal.timeout(4000) }).catch(() => null);
    if (!t?.connected || !p?.live || String(p.account) !== String(t.account) || !(p.balance > 0)) throw Error("Log eerst in MetaTrader in op de rekening waarmee je opnieuw begint en wacht tot hij hier verbonden is.");
    if (p.positions.length || t.open > 0 || t.pending > 0) throw Error("Op rekening " + p.account + " staan nog open trades of orders. Sluit die eerst bij Trades of in MetaTrader.");
    return { t, p };
  }
  // Het programma blijft wat het was. Nog nooit iets ingevuld: FTMO 2-Step. De fase wordt altijd de eerste.
  function profiel(start, valuta, sleutel) {
    const oud = tvwFundedProfile || {}, eigen = !Object.hasOwn(tvwFundedPrograms, oud.program), leeg = eigen && !(oud.target > 0) && !(oud.total > 0);
    const program = leeg ? "ftmo-2" : eigen ? "custom" : oud.program;
    return { ...tvwFundedDefault, ...(program === "custom" ? { firm: oud.firm, phase: oud.phase, daily: oud.daily, total: oud.total, target: oud.target } : {}), legacy: !!oud.legacy,
      program, stage: tvwFundedPrograms[program]?.stages[0][0] || "", currency: valuta, start, measuredAt: Date.now(), boundAccountKey: sleutel };
  }
  const naamVan = p => { const r = tvwFundedRules(p); return (r.program ? r.program.firm + " " + r.program.name + ", " : "") + (r.phase || "eigen regels"); };
  const meterFase = p => +tvwFundedRules(p).target === 5 ? 2 : 1;
  const tactiekNu = () => { const s = tvwLive.config?.strategies || []; return s.some(tvwIsHaal) ? "halen" : s.some(tvwIsHoud) ? "funded" : s.includes(tvwChalPack13) ? "1.3" : s.some(tvwIsPlus) ? "plus" : s.some(tvwIsRust) ? "rustig" : s.some(tvwIsSnel) ? "snel" : ""; };

  async function begin({ account, start, alles }) {
    if (!(start >= 1 && start <= 1e9)) throw Error("Vul het startsaldo in.");
    const { p } = await rekening(), nu = Date.now(), klaar = [], niet = [];
    if (String(p.account) !== String(account)) throw Error("In MetaTrader staat nu een andere rekening open. Klik opnieuw op Opnieuw beginnen.");
    const eva = await tvwBridge("funded-guard");
    if (eva.connected && eva.enabled) { await tvwBridge("funded-guard", { enabled: false, accountKey: eva.key }); klaar.push("De Funded-bewaking staat uit. Hij rekende nog met de oude grenzen."); }
    const oud = tvwFundedProfile || {}, nieuw = profiel(start, p.currency, eva.connected ? eva.key : null);
    await bewaar("funded-profiel", nieuw);
    tvwFundedProfile = nieuw; tvwFundGoalHit = false; localStorage.removeItem("tvw-high-balance." + p.account);
    klaar.unshift("Funded: " + naamVan(nieuw) + ", startsaldo " + tvwMoney(start, p.currency) + ".");
    if (tvwSnelRondes[String(p.account)]?.ronde) { await tvwSnel.sluitAf(p.account); klaar.push("De oude ronde is afgesloten. De volgende begint zodra je de sessie start."); }
    try {
      const m = await tvwBridge("meter"), tactiek = tactiekNu() || m.tactiek;
      if (m.verbonden && tactiek) { await tvwBridge("meter-instellen", { account: m.account, start: m.vandaag, saldo: start, fase: meterFase(nieuw), tactiek }); klaar.push("De demo-meter begint vandaag opnieuw."); }
    } catch (e) { niet.push("De demo-meter is niet omgezet: " + e.message + " Dat kan ook zelf bij Controle."); }
    const vorige = { at: nu, alles, account: String(p.account), naam: oud.start > 0 ? naamVan(oud) : "", start: oud.start > 0 ? oud.start : null, eind: p.balance, valuta: p.currency };
    const stand = { vanaf: alles ? Date.now() : tvwOpnieuw.vanaf, eerder: [vorige, ...tvwOpnieuw.eerder].slice(0, 20) };
    await bewaar("opnieuw", stand); tvwOpnieuw = stand;
    if (alles) {
      tvwManualWarnings = []; tvwLive.session = null; await tvwDoc("live", tvwLive);
      klaar.push("Je geschiedenis begint vanaf nu. Oude trades, resultaten en wat het kantoor daarvan leerde tellen niet meer mee.");
    }
    allesNieuw();
    return { klaar, niet };
  }
  async function terughalen() {
    if (!window.confirm("Oude trades en resultaten weer laten zien en meetellen?")) return;
    const stand = { ...tvwOpnieuw, vanaf: 0 };
    await bewaar("opnieuw", stand); tvwOpnieuw = stand; allesNieuw(); toast("De oude geschiedenis is terug.");
  }

  async function open() {
    const { p } = await rekening(), eva = await tvwBridge("funded-guard").catch(() => ({})), straks = profiel(p.balance, p.currency, null);
    const saldo = node("input", { type: "number", min: 1, step: "0.01", value: p.balance }), melding = node("p", { class: "small", role: "status" });
    const keus = (waarde, titel, tekst) => node("label", { class: "radiorow" }, node("input", { type: "radio", name: "opnieuw", value: waarde, checked: waarde === "funded" }), node("span", {}, titel, node("small", {}, tekst)));
    const vak = node("div", { class: "stack", id: "opnieuw" });
    const ja = node("button", { type: "button", class: "primary", onclick: async () => {
      ja.disabled = true; melding.textContent = "Bezig…";
      try {
        const { klaar, niet } = await begin({ account: p.account, start: Math.round(saldo.valueAsNumber * 100) / 100, alles: vak.querySelector("input[name=opnieuw]:checked").value === "alles" });
        vak.replaceChildren(node("p", {}, node("strong", {}, "Klaar. Je begint opnieuw.")), node("ul", {}, ...klaar.map(x => node("li", {}, x))), ...niet.map(x => node("p", { class: "tvw-sell" }, x)),
          node("p", {}, "Ga nu naar Overzicht > Live, kies je tactiek en klik op Start sessie."), tvwButton("Sluiten", closeModal));
      } catch (e) { melding.textContent = e.message; ja.disabled = false; }
    } }, "Opnieuw beginnen");
    vak.append(node("p", {}, "Voor als je uit de challenge bent gezet, of als je op een demo opnieuw begint. In MetaTrader verandert niets."),
      node("p", {}, node("strong", {}, "Rekening " + p.account + " · " + (p.mode === "demo" ? "demo" : "live") + " · saldo " + tvwMoney(p.balance, p.currency))),
      node("p", { class: "small" }, "Wil je met een rond bedrag beginnen? Log dan eerst in MetaTrader in op een nieuwe rekening."),
      node("fieldset", {}, node("legend", {}, "Wat begint opnieuw?"),
        keus("funded", "Alleen Funded", "Weer bij de eerste fase, met een nieuw startsaldo. Ook de ronde en de demo-meter beginnen opnieuw. Je trades en resultaten blijven staan."),
        keus("alles", "Funded en geschiedenis", "Ook je trades, je resultaten en wat het kantoor daarvan leerde beginnen vanaf nu, voor alle rekeningen. Je kunt ze later terughalen.")),
      field("Startsaldo (" + p.currency + ")", saldo),
      node("p", { class: "small" }, "Het wordt " + naamVan(straks) + ". Een ander programma kies je daarna op het Funded-scherm." + (eva.enabled ? " De Funded-bewaking gaat uit, want die rekent nog met de oude grenzen." : "")),
      node("div", { class: "tvw-toolbar" }, ja, tvwButton("Annuleren", closeModal)), melding, ...eerder());
    openModal("Opnieuw beginnen", vak);
  }
  const eerder = () => tvwOpnieuw.eerder.length ? [node("details", {}, node("summary", {}, "Eerdere keren · " + tvwOpnieuw.eerder.length), ...tvwOpnieuw.eerder.map(x => node("p", { class: "small" },
    tvwMoment(x.at) + " · rekening " + x.account + (x.naam ? " · " + x.naam : "") + " · " + (x.start ? "van " + tvwMoney(x.start, x.valuta) + " naar " : "eindsaldo ") + tvwMoney(x.eind, x.valuta))))] : [];

  // De knop voor bij Funded en Resultaten.
  const knop = () => tvwLocal ? tvwButton("Opnieuw beginnen", open) : null;
  // Staat er oude geschiedenis verborgen, dan staat dat erbij met een knop om hem terug te halen.
  const sinds = () => tvwOpnieuw.vanaf ? node("div", { class: "tvw-toolbar" }, node("span", { class: "small" }, "Je geschiedenis begint op " + tvwMoment(tvwOpnieuw.vanaf) + ". Oudere trades tellen niet mee."), tvwButton("Oude geschiedenis terughalen", terughalen)) : null;
  window.tvwHerstart = { knop, sinds, open, begin, terughalen };
})();
