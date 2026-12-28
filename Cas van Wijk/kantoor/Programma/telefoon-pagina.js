// De telefoonpagina van Team van Wijk (telefoon.cjs). Leest elke 10 seconden de stand en kan verder niets.
(() => {
  "use strict";
  // De sleutel staat achter het # in de link van de QR-code. Hij blijft daar staan, zodat de pagina ook vanaf je beginscherm werkt.
  // Hij wordt ook op deze telefoon bewaard, zodat een tik op een melding de juiste pagina opent.
  const uitLink = new URLSearchParams(location.hash.slice(1)).get("sleutel") || "", kluis = (x => { try { if (x) localStorage.setItem("sleutel", x); return localStorage.getItem("sleutel") || ""; } catch { return ""; } })(uitLink);
  const sleutel = uitLink || kluis, $ = q => document.querySelector(q), ams = "Europe/Amsterdam";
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
    li.append(r, maak("small", onder), maak("p", x.waarom || ""));
    if (x.sluit) li.append(maak("p", x.sluit));
    if (x.meer?.length) {
      // Openklappen moet blijven staan als de pagina ververst.
      const d = maak("details"), k = sleutelVan(x); d.open = uitgeklapt.has(k);
      d.addEventListener("toggle", () => d.open ? uitgeklapt.add(k) : uitgeklapt.delete(k));
      d.append(maak("summary", "Meer uitleg"), ...x.meer.map(t => maak("p", t))); li.append(d);
    }
    return li;
  }
  const uitgeklapt = new Set(), sleutelVan = x => [x.markt, x.van || x.tot, x.instap, x.lots].join();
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
    waarom(t?.waarom);
    lijst("#open", s.open.map(x => trade(x, v, [x.deel, "in op " + nl(x.instap), "nu " + nl(x.koers), x.stop > 0 ? "stop " + nl(x.stop) : "geen stop", tijd(x.van)].filter(Boolean).join(" · "))), "Er staat nu niets open. Dat is normaal, vaak is er urenlang niets.");
    lijst("#dicht", s.dicht.map(x => trade(x, v, [x.deel, tijd(x.tot)].filter(Boolean).join(" · "))), "Nog niets gesloten.");
    lijst("#meldingen", (t?.meldingen || []).map(m => { const li = maak("li", m.tekst + (m.n > 1 ? " (" + m.n + "×)" : "")); li.prepend(maak("small", tijd(m.at) + " "), document.createElement("br")); return li; }), "Nog geen meldingen.");
  }
  // ---- V27.57: melding bij elke trade ----
  let dienst = null, mijn = null, publiek = "", druk = false;
  const kan = "serviceWorker" in navigator && "PushManager" in window && "Notification" in window, iphone = /iPhone|iPad|iPod/.test(navigator.userAgent) || navigator.maxTouchPoints > 1 && /Macintosh/.test(navigator.userAgent);
  const uit64 = t => Uint8Array.from(atob(t.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0)), in64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  function meldvak(tekst = "", fout = false) {
    const p = $("#melding p"), blok = kan && Notification.permission === "denied", staat = !!mijn && !blok;
    $("#melding").hidden = false; p.className = fout || blok ? "rood" : "zacht";
    p.textContent = tekst || (!window.isSecureContext ? "Wil je een melding bij elke trade? Klik in het kantoor bij Controle > Team op je telefoon op Meldingen mogelijk maken en scan daarna de nieuwe code." :
      !kan ? iphone ? "Zet deze pagina eerst op je beginscherm: tik op Delen en dan op Zet op beginscherm. Open hem daarna via het nieuwe icoon." : "Deze browser kan geen meldingen tonen. Open de link in Chrome." :
      blok ? "Meldingen zijn geblokkeerd. Zet ze bij de instellingen van je telefoon aan voor deze pagina." :
      staat ? "Staat aan. Je krijgt een melding als er een trade is gemaakt of gesloten." : "Krijg een melding als er een trade is gemaakt of gesloten.");
    $("#aan").hidden = !window.isSecureContext || !kan || blok || staat; $("#proef").hidden = $("#uit").hidden = !staat;
    for (const k of document.querySelectorAll("#melding button")) k.disabled = druk;
  }
  async function vraag(wat, a) {
    const r = await fetch("/melding", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + sleutel }, signal: AbortSignal.timeout(80000),
      body: JSON.stringify({ wat, endpoint: a.endpoint, ...(wat === "aan" ? { p256dh: in64(a.getKey("p256dh")), auth: in64(a.getKey("auth")) } : {}) }) });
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
  knop("#uit", async () => { await vraag("uit", mijn); await mijn.unsubscribe(); mijn = null; return "Meldingen staan uit."; });

  async function haal() {
    if (bezig) return;
    bezig = true; clearTimeout(klok);
    try {
      const r = await fetch("/stand", { headers: { Authorization: "Bearer " + sleutel }, cache: "no-store", signal: AbortSignal.timeout(12000) });
      if (r.status === 401) { $("#inhoud").hidden = true; licht("rood", "● Geen toegang", "Open in het kantoor Controle > Team op je telefoon en scan de QR-code opnieuw."); return; }
      if (!r.ok) throw Error();
      const s = await r.json(); toon(s); bereid(s.melding);
    } catch {
      licht("rood", "● Geen verbinding met het kantoor", (laatst ? "Wat hieronder staat is van " + tijd(laatst) + ". " : "") + "Kijk eerst of Tailscale op je telefoon aan staat. Staat die aan, dan is je VPS of het kantoor uit.");
    } finally { bezig = false; klok = setTimeout(haal, document.hidden ? 60000 : 10000); }
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden) haal(); });
  addEventListener("hashchange", () => location.reload());
  haal();
})();
