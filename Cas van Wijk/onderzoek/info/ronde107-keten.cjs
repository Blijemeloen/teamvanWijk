// Ronde 107, narekening van de herstart. Los geschreven: eigen ketting van rekeningen, alleen de motor en onderdelen uit de opgegeven map (ook van vóór ronde 107, commit 31a42c6).
// node info/ronde107-keten.cjs <map onderzoek, volledig pad> <jaar> <hoogstens K rekeningen> <dagen controle tussen de fases> <high|x3>
// ok = zoals p38 telt, streng = beide fases (met de vierde handelsdag) echt binnen 90 dagen, eersteKwijt = eerste rekening verloren
const [,, R, jaar, K, wacht, cost] = process.argv, path = require('path'), q = f => require(path.join(R, 'o2', f));
const { MK } = q('mkt.cjs'), { prep, phase } = q('engP.cjs'), { donH, combo } = q('stratH.cjs'), { gptA } = q('stratA.cjs'), { wrap } = q('cand2.cjs');
const D = 864e5, M = MK.XAU.M(), einde = Date.UTC(2026, 11, 1), y = +jaar;
const goud = combo([wrap(donH({ N: 48, X: 24, sk: 3, U: 4, step: 1, tf: 0, both: false, tag: 'T' }), .7), wrap(gptA({ M, N: 120, thr: 2 }), .8)]);
const btc = combo([wrap(donH({ N: 96, X: 24, sk: 3, U: 3, step: 1, tf: 0, both: false, tag: 'B' }), 1)]);
const P = prep([{ name: 'XAU', H: MK.XAU.H(), M, cfg: MK.XAU, S: goud, w: 1 }, { name: 'BTC5', H: MK.BTC5.H(), M: MK.BTC5.M(), cfg: MK.BTC5, S: btc, w: .5 }]);
const k0 = t => { let i = 0, j = P.T.length; while (i < j) { const m = (i + j) >> 1; P.T[m] < t ? i = m + 1 : j = m } return i };
const nieuw = () => ({ r: 1.25, cost, eqCap: 4.5 });                 // vast risico, geen rem, geen filter; min(0,90) zit in de motor
const a = Date.UTC(y, 0, 1), b = Math.min(Date.UTC(y, 11, 31), einde - 90 * D), n = { ok: 0, streng: 0, kwijt: 0, tijd: 0, kocht: 0 }, eerste = { kwijt: 0 }; let vec = '', voorbeeld = null;
for (let s = 0; s < 183; s++) {
  const start = a + Math.round((b - a) / D * s / 182) * D, stop = start + 90 * D; let dag = start, uitslag = 'tijd', klaar = 0; const log = [];
  for (let i = 0; i < +K && dag < stop; i++) {
    n.kocht++; const f1 = phase(P, k0(dag), stop, 10, nieuw());
    if (f1.res === 0) { uitslag = 'tijd'; log.push('fase 1 tijd op'); break }
    if (f1.res < 0) { if (!i) eerste.kwijt++; uitslag = 'kwijt'; log.push(iso(dag) + ' tot ' + iso(f1.t) + ' kwijt in fase 1 (' + f1.why + ')'); dag = Math.floor(f1.t / D) * D + D; continue }
    const d2 = Math.floor(f1.t / D) * D + D + +wacht * D; if (d2 >= stop) { uitslag = 'tijd'; break }
    const f2 = phase(P, k0(d2), stop, 5, nieuw());
    if (f2.res === 0) { uitslag = 'tijd'; log.push(iso(dag) + ' fase 1 gehaald ' + iso(f1.t) + ', fase 2 tijd op'); break }
    if (f2.res < 0) { if (!i) eerste.kwijt++; uitslag = 'kwijt'; log.push(iso(dag) + ' fase 1 gehaald ' + iso(f1.t) + ', kwijt in fase 2 ' + iso(f2.t)); dag = Math.floor(f2.t / D) * D + D; continue }
    uitslag = 'ok'; klaar = f2.t; log.push(iso(dag) + ' fase 1 gehaald ' + iso(f1.t) + ', fase 2 gehaald ' + iso(f2.t)); break
  }
  if (uitslag === 'ok') { n.ok++; if (klaar <= stop) n.streng++ } else n[uitslag]++;
  vec += uitslag === 'ok' ? 1 : uitslag === 'kwijt' ? 'x' : 0; if (log.length >= 3 && uitslag === 'ok' && !voorbeeld) voorbeeld = log;
}
function iso(t) { return new Date(t).toISOString().slice(0, 10) }
console.log(JSON.stringify({ jaar: y, K: +K, wacht: +wacht, cost, ...n, kocht: +(n.kocht / 183).toFixed(2), eersteKwijt: eerste.kwijt, vec, voorbeeld }));
