// De telefoonpagina van Team van Wijk (telefoon.cjs). Leest elke 10 seconden de stand en kan verder niets.
(() => {
  "use strict";
  // De sleutel staat achter het # in de link van de QR-code. Hij blijft daar staan, zodat de pagina ook vanaf je beginscherm werkt.
  const sleutel = new URLSearchParams(location.hash.slice(1)).get("sleutel") || "", $ = q => document.querySelector(q), ams = "Europe/Amsterdam";
  const nl = (n, d = 2) => new Intl.NumberFormat("nl-NL", { minimumFractionDigits: d, maximumFractionDigits: d }).format(n);
  const tijd = t => new Date(t).toLocaleString("nl-NL", { timeZone: ams, ...(Date.now() - t > 72e6 ? { weekday: "short", day: "numeric", month: "short" } : {}), hour: "2-digit", minute: "2-digit" });
  const maak = (soort, tekst = "", klas = "") => { const e = document.createElement(soort); e.textContent = tekst; e.className = klas; return e; };
  const markt = m => /^XAU/.test(m) ? "Goud" : /^BTC/.test(m) ? "Bitcoin" : m, kleur = n => n > 0 ? "groen" : n < 0 ? "rood" : "", plus = (n, v) => (n > 0 ? "+" : "") + nl(n) + (v ? " " + v : "");
  let laatst = 0, klok = 0, bezig = false;

  function licht(soort, kop, tekst) {
    const k = $("#licht strong"); k.className = soort; k.textContent = kop; $("#licht p").textContent = tekst;
  }
  const paren = (dl, rij) => dl.replaceChildren(...rij.flatMap(([a, b, klas]) => [maak("dt", a), maak("dd", b, klas)]));
  function lijst(id, rij, leeg) { $(id).replaceChildren(...(rij.length ? rij : [maak("li", leeg, "zacht")])); }
  function trade(x, valuta, onder) {
    const li = maak("li"), r = maak("div", "", "regel");
    r.append(maak("span", markt(x.markt) + (x.kant === "LONG" ? " koop" : " verkoop") + " · " + nl(x.lots) + " lot"), maak("b", plus(x.winst, valuta), kleur(x.winst)));
    li.append(r, maak("small", onder)); return li;
  }
  function toon(s) {
    laatst = Date.now();
    $("#inhoud").hidden = false; $("#tijd").textContent = tijd(s.nu);
    licht(s.kleur, { groen: "● Alles werkt", oranje: "● Werkt, met een let op", rood: "● Er is iets mis" }[s.kleur],
      s.redenen.join(" ") || (s.altijd ? "Loopt 24/7 door. " : "") + "Het team keek om " + tijd(s.gekeken) + " voor het laatst.");
    const g = s.geld, v = g?.valuta || "";
    $("#geld").hidden = !g;
    if (g) {
      $("#vermogen").textContent = nl(g.vermogen) + " " + v;
      paren($("#geld dl"), [["Saldo", nl(g.saldo) + " " + v], ...(g.vandaag === null ? [] : [["Vandaag", plus(g.vandaag, v), kleur(g.vandaag)]]), ...(g.vers ? [] : [["Gemeten", tijd(g.at)]]), ["Rekening", s.soort || "onbekend"]]);
    }
    const t = s.team;
    $("#team").hidden = !t;
    if (t) {
      $("#team h2").textContent = (t.tactiek || "Geen tactiek") + (t.fase ? " · " + t.fase : "");
      $("#team p").textContent = t.uitleg; $("#team p").hidden = !t.uitleg;
      paren($("#team dl"), [...t.regels.filter(r => !["Vermogen nu", "Vandaag"].includes(r[0])), ...(s.stil === null ? [] : [["Stilstand in 24 uur", s.stil ? s.stil + " min" : "geen"]])]);
    }
    lijst("#open", s.open.map(x => trade(x, v, [x.deel, "in op " + nl(x.instap), "nu " + nl(x.koers), x.stop > 0 ? "stop " + nl(x.stop) : "geen stop", tijd(x.van)].filter(Boolean).join(" · "))), "Er staat nu niets open. Dat is normaal, vaak is er urenlang niets.");
    lijst("#dicht", s.dicht.map(x => trade(x, v, [x.deel, tijd(x.tot)].filter(Boolean).join(" · "))), "Nog niets gesloten.");
    lijst("#meldingen", (t?.meldingen || []).map(m => { const li = maak("li", m.tekst + (m.n > 1 ? " (" + m.n + "×)" : "")); li.prepend(maak("small", tijd(m.at) + " "), document.createElement("br")); return li; }), "Nog geen meldingen.");
  }
  async function haal() {
    if (bezig) return;
    bezig = true; clearTimeout(klok);
    try {
      const r = await fetch("/stand", { headers: { Authorization: "Bearer " + sleutel }, cache: "no-store", signal: AbortSignal.timeout(12000) });
      if (r.status === 401) { $("#inhoud").hidden = true; licht("rood", "● Geen toegang", "Open in het kantoor Controle > Team op je telefoon en scan de QR-code opnieuw."); return; }
      if (!r.ok) throw Error();
      toon(await r.json());
    } catch {
      licht("rood", "● Geen verbinding met het kantoor", (laatst ? "Wat hieronder staat is van " + tijd(laatst) + ". " : "") + "Kijk eerst of Tailscale op je telefoon aan staat. Staat die aan, dan is je VPS of het kantoor uit.");
    } finally { bezig = false; klok = setTimeout(haal, document.hidden ? 60000 : 10000); }
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden) haal(); });
  addEventListener("hashchange", () => location.reload());
  haal();
})();
