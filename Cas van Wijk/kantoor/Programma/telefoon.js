// V27.55: het deel Team op je telefoon bij Controle, en elke 15 seconden een korte stand voor de telefoonpagina (telefoon.cjs). Leest alleen.
(() => {
  "use strict";
  let vak = null, vorige = "", bezig = false;

  // ---- Wat de telefoon van het kantoorvenster krijgt ----
  function verslag() {
    const s = tvwLive.session, loopt = !!(s?.active || s?.wacht), cfg = (loopt ? s : tvwLive).config || {}, namen = cfg.strategies || [], account = String(s?.account || tvwTerminal?.account || "");
    const zonder = x => { const t = String(x ?? ""); return account.length > 3 ? t.replaceAll(account, "van MT5") : t; };
    const uit = { tactiek: namen.length === 1 ? tvwKeuzes.find(k => k.goed.strategies[0] === namen[0])?.naam || namen[0] : namen.length ? namen.length + " tactieken" : "", fase: "", uitleg: "", signalen: loopt && !cfg.auto, regels: [],
      meldingen: (s?.log || []).slice(0, 15).map(x => ({ at: x.at, tekst: zonder(x.line), n: x.n || 1 })) };
    // Dezelfde regels als de tegel bij Overzicht > Live, dus de telefoon rekent zelf niets uit.
    const eigen = namen.length === 1 && [tvwIsHaal, tvwIsHoud, tvwIsPlus, tvwIsSnel].some(f => f(namen[0])), tegel = eigen ? window.tvwSnel?.tegel() : null;
    if (tegel) {
      const kop = tegel.querySelector("strong")?.textContent.split(" · ").slice(1).join(" · ") || "";
      uit.fase = kop.startsWith("rekening") ? "" : kop;
      uit.uitleg = zonder([...tegel.children].find(x => x.tagName === "P" && !x.className)?.textContent);
      uit.regels = [...tegel.querySelectorAll(".tvw-grid>div")].map(d => [d.children[0]?.textContent || "", zonder(d.children[1]?.textContent)]);
    }
    return uit;
  }
  async function stuur() {
    // Loopt de sessie in een ander venster, dan vertelt dat venster het.
    if (!tvwLocal || tvwElders) return;
    try { await tvwBridge("telefoon-stand", verslag()); } catch {}
  }

  // ---- Het deel bij Controle ----
  const plaatje = (pad, naam) => {
    const NS = "http://www.w3.org/2000/svg", s = document.createElementNS(NS, "svg"), p = document.createElementNS(NS, "path"), n = 45;
    for (const [a, v] of Object.entries({ viewBox: `-4 -4 ${n} ${n}`, width: 230, height: 230, role: "img", "aria-label": naam, style: "background:#fff;border-radius:8px;max-width:100%", "shape-rendering": "crispEdges" })) s.setAttribute(a, v);
    p.setAttribute("d", pad); p.setAttribute("fill", "#000"); s.append(p); return s;
  };
  function teken(x) {
    const nieuw = JSON.stringify(x);
    if (nieuw === vorige) return;
    vorige = nieuw;
    const a = x.adressen?.[0], knop = (naam, aan, klas) => node("button", { type: "button", class: klas, onclick: () => zet(aan) }, naam);
    vak.replaceChildren(...[node("h2", {}, "Team op je telefoon"),
      node("p", {}, node("span", { class: "merk " + (a ? "goed" : "let") }, a ? "● AAN" : x.aan ? "● WACHT" : "● UIT"), a ? "Scan de code met de camera van je telefoon." : x.aan ? "Tailscale draait nog niet op deze computer." : "Je tactiek, saldo, trades en meldingen op je telefoon. Alleen kijken."),
      x.fout ? node("p", { class: "fout" }, x.fout) : null,
      a ? plaatje(a.qr, "QR-code voor je telefoon") : null,
      a ? node("p", { class: "small" }, "Zet de pagina daarna op je beginscherm. Op iPhone via Delen, op Android via het menu met de puntjes. Deel deze code met niemand: wie hem heeft en in jouw Tailscale zit, kan meekijken.") : null,
      x.aan && x.muur === false ? node("p", { class: "let" }, "De firewall van Windows kon niet worden aangepast. Opent de pagina niet op je telefoon? Zet de telefoon hier uit, sluit het zwarte venster, start START-VPS.cmd met rechtsklik > Als administrator uitvoeren en zet hem weer aan.") : null,
      !a ? node("ol", { class: "small" }, ...["Installeer Tailscale op deze computer (tailscale.com/download) en log in.", "Installeer Tailscale op je telefoon en log in met hetzelfde account.", x.aan ? "Wacht een halve minuut. De code verschijnt hier vanzelf." : "Klik hieronder op Telefoon aanzetten en scan de code."].map(t => node("li", {}, t))) : null,
      node("div", { class: "rij" }, x.aan ? knop("Telefoon uitzetten", false, "secondary") : knop("Telefoon aanzetten", true, "primary")),
      x.aan ? node("p", { class: "small" }, "Uitzetten maakt de code ongeldig. Zet je hem weer aan, dan scan je een nieuwe.") : null].filter(Boolean));
  }
  const mis = e => teken({ aan: false, adressen: [], fout: "Geen contact met het kantoor: " + e.message });
  async function ververs() {
    if (!vak || bezig || view.page !== "hulp") return;
    if (!tvwLocal) return teken({ aan: false, adressen: [], fout: "Dit werkt in het kantoor op je pc of VPS." });
    try { const x = await tvwBridge("telefoon"); if (!bezig) teken(x); } catch (e) { mis(e); }
  }
  async function zet(aan) {
    if (bezig) return;
    bezig = true;
    try { teken(await tvwBridge("telefoon-zet", { aan })); toast(aan ? "De telefoonpagina staat aan." : "De telefoonpagina staat uit."); } catch (e) { toast(e.message); }
    bezig = false;
  }
  window.tvwTelefoon = { toon(plek) { vak = plek; ververs(); }, verslag };
  setInterval(stuur, 15000); setTimeout(stuur, 4000); setInterval(ververs, 10000);
})();
