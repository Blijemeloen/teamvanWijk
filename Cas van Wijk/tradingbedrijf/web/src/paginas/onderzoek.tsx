import { useEffect, useMemo, useState } from 'react'
import { type Alles, getal, haal, plus, strat, stuur, tijd, useData } from '../api'
import { Cijfer, Fout, Knop, Leeg, Lijn, Merk, Oordeel, Tabel, Vlak } from '../ui'
import { NAMEN } from './markt'

const inst = (p: Alles) => Object.entries(p).map(([k, v]) => `${k} ${v}`).join(', ')

export function Strategieen() {
  const { data: d, fout, ververs } = useData('onderzoek', 60000)
  if (!d) return <Fout tekst={fout} />
  const mag = d.rijen.filter((x: Alles) => x.oordeel === 'GOEDGEKEURD' || x.oordeel === 'KANDIDAAT').sort((a: Alles, b: Alles) => b.eindtest.maand_pct - a.eindtest.maand_pct)
  const best = Math.max(...mag.map((x: Alles) => x.eindtest.maand_pct), 0)
  return (
    <div className="grid gap-4">
      <Vlak titel="Stand van zaken">
        <p className="max-w-[80ch]">{d.rijen.filter((x: Alles) => x.oordeel === 'GOEDGEKEURD').length === 0 ? 'Geen enkele strategie is bewezen goed genoeg.' : 'Er zijn goedgekeurde strategieën.'} Het doel van 5% per maand is niet gehaald: de beste kandidaat haalde {getal(best)}% per maand in de eindtest, bij 0,25% risico per trade. Kandidaten mogen alleen meedoen op papier en demo, om te zien of ze standhouden.</p>
      </Vlak>
      <Vlak titel="Mag meedoen op papier en demo">
        <Tabel leeg="Er mag nu geen strategie meedoen." kop={['Strategie', 'Markt', 'Stijl', 'Oordeel', 'Per maand (2025)', 'Per maand (2026)', 'Trades 2026', 'Drawdown 2026', 'Kans geen toeval', 'Gebruiken']} rijen={mag.map((x: Alles) => { const naam = `${x.strategie}|${x.markt}`; return [<b>{strat(x.strategie)}</b>, x.markt, `${x.stijl}, ${x.tijdframe}`, <Oordeel o={x.oordeel} />, plus(x.validatie.maand_pct) + '%', plus(x.eindtest.maand_pct) + '%', x.eindtest.trades, getal(x.eindtest.max_drawdown_pct, 1) + '%', getal(x.deflated_sharpe * 100, 1) + '%',
          <input type="checkbox" aria-label={`${strat(x.strategie)} op ${x.markt} gebruiken`} checked={!d.uit.includes(naam)} onChange={async e => { await stuur('strategie', { naam, aan: e.target.checked }); ververs() }} />] })} />
        <p className="text-zacht text-sm mt-3 max-w-[80ch]">Kans geen toeval: na {getal(d.rijen.reduce((a: number, x: Alles) => a + x.varianten, 0), 0)} geprobeerde instellingen ziet de beste er altijd goed uit. Pas vanaf 95% heet een strategie goedgekeurd.</p>
      </Vlak>
      <Vlak titel="Eisen waar elke strategie langs moet"><ol className="list-decimal pl-5 grid gap-1">{Object.values(d.eisen as Record<string, string>).map(e => <li key={e}>{e}</li>)}<li>Daarna gaat 2026 één keer open: winst, ook bij dubbele kosten</li></ol></Vlak>
    </div>
  )
}

export function Backtesting() {
  const { data: d, fout } = useData('onderzoek', 60000)
  const [m, zetM] = useState(''), [o, zetO] = useState(''), [k, zetK] = useState(''), [r, zetR] = useState<Alles>(null)
  const rijen = useMemo(() => (d?.rijen ?? []).filter((x: Alles) => (!m || x.markt === m) && (!o || x.oordeel === o)).sort((a: Alles, b: Alles) => (b.eindtest?.maand_pct ?? -99) - (a.eindtest?.maand_pct ?? -99) || (b.validatie.expectancy_R ?? -9) - (a.validatie.expectancy_R ?? -9)), [d, m, o])
  useEffect(() => { zetR(null); if (k) haal('onderzoek/' + k).then(zetR); scrollTo(0, 0) }, [k])
  if (!d) return <Fout tekst={fout} />
  if (k) return <div className="grid gap-4"><div><Knop doe={() => zetK('')}>Terug naar de lijst</Knop></div>{r ? <Rapport x={r} eisen={d.eisen} /> : <Leeg>Laden…</Leeg>}</div>
  return (
    <div className="grid gap-4">
      <div className="flex flex-wrap gap-3">
        <label className="flex items-center gap-2"><span className="text-zacht">Markt</span><select className="!w-auto" value={m} onChange={e => zetM(e.target.value)}><option value="">Alle</option>{NAMEN.map(n => <option key={n}>{n}</option>)}</select></label>
        <label className="flex items-center gap-2"><span className="text-zacht">Oordeel</span><select className="!w-auto" value={o} onChange={e => zetO(e.target.value)}><option value="">Alle</option>{['GOEDGEKEURD', 'KANDIDAAT', 'AFGEKEURD IN EINDTEST', 'AFGEKEURD'].map(n => <option key={n}>{n}</option>)}</select></label>
      </div>
      <Vlak titel={`${rijen.length} rapporten`}><Tabel leeg="Geen rapporten met deze keuze." kop={['Strategie', 'Markt', 'Oordeel', 'Trades 2025', 'Gemiddeld 2025', 'Profit factor', 'Gezakt voor', '']} rijen={rijen.slice(0, 150).map((x: Alles) => [<b>{strat(x.strategie)}</b>, x.markt, <Oordeel o={x.oordeel} />, x.validatie.trades, plus(x.validatie.expectancy_R) + 'R', getal(x.validatie.profit_factor), Object.entries(x.eisen).filter(e => !e[1]).map(e => e[0].replaceAll('_', ' ')).join(', ') || (x.oordeel === 'AFGEKEURD IN EINDTEST' ? 'eindtest' : '–'), <Knop doe={() => zetK(x.sleutel)}>Rapport</Knop>])} />{rijen.length > 150 && <p className="text-zacht mt-2">De eerste 150 staan hier. Kies een markt of oordeel om de rest te zien.</p>}</Vlak>
    </div>
  )
}

const CIJFERS: [string, string, number, string][] = [['trades', 'Trades', 0, ''], ['netto_pct', 'Nettoresultaat', 2, '%'], ['maand_pct', 'Per maand', 2, '%'], ['winrate', 'Winrate', 1, '%'], ['profit_factor', 'Profit factor', 2, ''], ['max_drawdown_pct', 'Maximale drawdown', 1, '%'], ['sharpe', 'Sharpe', 2, ''], ['sortino', 'Sortino', 2, ''], ['expectancy_R', 'Gemiddeld per trade', 3, 'R'], ['risk_reward', 'Winst tegenover verlies', 2, ''], ['gem_winst_R', 'Gemiddelde winst', 2, 'R'], ['gem_verlies_R', 'Gemiddeld verlies', 2, 'R'], ['langste_verliesreeks', 'Langste verliesreeks', 0, ''], ['kosten_R', 'Kosten per trade', 3, 'R']]

function Rapport({ x, eisen }: { x: Alles; eisen: Record<string, string> }) {
  const r = x.rapport, kol: [string, Alles][] = [['Train 2023–2024', r.train], ['Validatie 2025', r.validatie], ['Walk-forward', r.walk_forward], ['Eindtest 2026', r.eindtest]]
  const e = r.eindtest ?? r.validatie
  return <>
    <Vlak titel={`${strat(x.strategie)} op ${x.markt}`} rechts={<Oordeel o={x.oordeel} />}>
      <p className="mb-3">{r.uitleg}. Kaarsen {r.tijdframe}, instellingen: {inst(r.instellingen)}. Koersen: {r.bron}. Bij 0,25% risico per trade, met spread, commissie, slippage en swap als aanname.</p>
      <Tabel leeg="" kop={['', ...kol.map(k => k[0])]} rijen={CIJFERS.map(([k, naam, d, h]) => [naam, ...kol.map(([, c]) => (c ? (typeof c[k] === 'number' ? getal(c[k], d) + h : '–') : <span className="text-zacht">dicht gebleven</span>))])} />
    </Vlak>
    <div className="grid gap-4 lg:grid-cols-2">
      <Vlak titel="Eisen"><ul className="grid gap-2">{Object.entries(r.eisen).map(([k, g]) => <li key={k} className="flex gap-2"><span className={g ? 'text-op' : 'text-neer'}>{g ? '✓' : '✗'}</span>{eisen[k]}</li>)}</ul></Vlak>
      <Vlak titel="Resultaat van 2023 tot en met 2025"><Lijn naam="Opgeteld in R" eenheid="R" punten={r.lijn.map((y: number, i: number) => ({ x: `trade ${i + 1}`, y }))} /></Vlak>
      <Vlak titel={`Zekerheid (${r.eindtest ? 'eindtest' : 'validatie'})`}>{e.expectancy_95 ? <div className="grid grid-cols-2 gap-4"><Cijfer naam="Gemiddeld, 95% tussen" waarde={<span className="text-base">{plus(e.expectancy_95[0])} en {plus(e.expectancy_95[1])}R</span>} /><Cijfer naam="Winrate, 95% tussen" waarde={<span className="text-base">{getal(e.winrate_95[0], 0)} en {getal(e.winrate_95[1], 0)}%</span>} /><Cijfer naam="Kans op verlies" waarde={getal(e.kans_verlies_pct, 0) + '%'} /><Cijfer naam="Kans op 5% drawdown" waarde={getal(e.kans_drawdown_5pct, 0) + '%'} /></div> : <Leeg>Te weinig trades.</Leeg>}<p className="text-zacht text-sm mt-3">Monte Carlo met 2.000 herhalingen. Kans dat het geen toeval is na alle pogingen: {getal(r.deflated_sharpe * 100, 1)}%.</p></Vlak>
      <Vlak titel="Per sessie en marktregime"><Tabel leeg="Geen trades." kop={['Groep', 'Trades', 'Winrate', 'Gemiddeld']} rijen={[...Object.entries(e.per_sessie ?? {}), ...Object.entries(e.per_regime ?? {})].map(([k, v]: Alles) => [k, v.trades, getal(v.winrate, 0) + '%', plus(v.expectancy_R) + 'R'])} /></Vlak>
      {r.eindtest_kosten && <Vlak titel="Bij hogere kosten"><Tabel leeg="" kop={['Kosten', 'Gemiddeld per trade']} rijen={[['normaal', plus(e.expectancy_R, 3) + 'R'], ['2 keer', plus(r.eindtest_kosten.x2, 3) + 'R'], ['3 keer', plus(r.eindtest_kosten.x3, 3) + 'R']]} /></Vlak>}
      <Vlak titel="Alle instellingen (2023–2025)"><div className="max-h-80 overflow-y-auto"><Tabel leeg="" kop={['Instellingen', 'Trades', 'Gemiddeld']} rijen={r.gevoeligheid.map((g: Alles) => [inst(g.instellingen), g.trades, plus(g.expectancy_R, 3) + 'R'])} /></div></Vlak>
    </div>
    {r.ml && <Vlak titel="Echt getraind model"><p className="mb-2">{r.ml.model}, {r.ml.rondes.length} keer getraind op steeds meer oude koersen. Vingerafdruk {r.ml.vingerafdruk}.</p><Tabel leeg="" kop={['Voorbeelden', 'Goed op onbekende koersen']} rijen={r.ml.rondes.map((g: Alles) => [getal(g.getraind_op, 0), getal(g.goed_buiten_training * 100, 1) + '%'])} /></Vlak>}
  </>
}

export function Onderzoek({ s }: { s: Alles }) {
  const { data: d, fout, ververs } = useData('onderzoek', 15000)
  const { data: k, ververs: v2 } = useData('koppelingen', 5000)
  const [t, zetT] = useState(''), [a, zetA] = useState<Alles>(null)
  if (!d) return <Fout tekst={fout} />
  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <Vlak titel="Eigen onderzoek" rechts={<Merk soort={d.loopt ? 'goud' : 'rust'}>{d.loopt ? 'ACTIEF' : 'INACTIEF'}</Merk>}>
        <div className="grid grid-cols-3 gap-4 mb-4"><Cijfer naam="Onderzoeken gedaan" waarde={d.rijen.length} /><Cijfer naam="Instellingen getest" waarde={getal(d.rijen.reduce((x: number, y: Alles) => x + y.varianten, 0), 0)} /><Cijfer naam="Nog te testen" waarde={d.open} /></div>
        <p className="text-zacht mb-3">Identiek onderzoek wordt herkend en overgeslagen. Een ronde doet twaalf nieuwe onderzoeken met lage prioriteit.</p>
        <Knop soort="goud" disabled={d.loopt || !d.open} doe={async () => { await stuur('onderzoek_start'); await ververs() }}>Nieuwe ronde starten</Knop>
      </Vlak>
      <Vlak titel="Vraag aan TradingAgents">
        <p className="text-zacht mb-3">Hun team van AI-analisten geeft tekst via je eigen Ollama. Het antwoord telt niet mee in een besluit en kan fouten bevatten.</p>
        <textarea rows={3} aria-label="Vraag" value={t} onChange={e => zetT(e.target.value)} placeholder="Bijvoorbeeld: welke factoren bewegen goud op dit moment?" />
        <div className="mt-3"><Knop disabled={t.trim().length < 5 || !s.taalmodel.model} doe={async () => zetA(await stuur('tradingagents', { tekst: t }))}>Vraag stellen</Knop></div>
        {a && <p className={`mt-3 whitespace-pre-wrap ${a.goed ? '' : 'text-neer'}`}>{a.tekst}</p>}
      </Vlak>
      <Vlak titel="Aangesloten GitHub-projecten" className="xl:col-span-2">
        <Tabel leeg="Laden…" kop={['Project', 'Doel', 'Licentie', 'Stand', 'Laatste proef', '']} rijen={(k ?? []).map((x: Alles) => [<span><b>{x.naam}</b><span className="block text-zacht text-[13px]">{x.repo}<br />{x.versie}</span></span>, x.doel, x.licentie, <Merk soort={x.stand === 'WERKT' ? 'goed' : x.stand === 'FOUT' ? 'fout' : 'rust'}>{x.bezig ? 'BEZIG' : x.stand}</Merk>, x.laatst.tekst ? <span>{x.laatst.tekst}<span className="block text-zacht text-[13px]">{tijd(x.laatst.t)}</span></span> : '–',
          x.aanwezig ? <Knop disabled={x.bezig} doe={async () => { await stuur(`koppelingen/${x.id}/proef`); await v2() }}>Testen</Knop> : <Knop disabled={x.bezig} bevestig={`${x.naam} installeren in een eigen map? Dit downloadt van ${x.versie.startsWith('@') ? 'npm' : 'PyPI'}.`} doe={async () => { await stuur(`koppelingen/${x.id}/installeer`); await v2() }}>Installeren</Knop>])} />
      </Vlak>
    </div>
  )
}
