import { useState } from 'react'
import { type Alles, getal, plus, prijs, strat, stuur, tijd, useData } from '../api'
import { Balk, Cijfer, Fout, Kant, Knop, Leeg, Lijn, Merk, Tabel, Vlak } from '../ui'

const reden = (e: string | null) => { try { const x = JSON.parse(e ?? '{}'); return x } catch { return {} } }

export function Posities({ s }: { s: Alles }) {
  const { data, fout, ververs } = useData('orders', 3000)
  const id = (p: Alles) => p.id ?? data.open_orders.find((o: Alles) => o.ticket === p.ticket)?.id
  return (
    <div className="grid gap-4">
      <Fout tekst={fout} />
      <Vlak titel="Open trades" rechts={<Merk soort="goud">{s.rekening === 'papier' ? 'Papier' : 'MT5-demo'}</Merk>}>
        <Tabel leeg={s.mt5.verbonden ? 'Er staan geen trades open.' : 'NIET VERBONDEN. Zonder MetaTrader 5 zijn open trades niet te lezen.'} kop={['Markt', 'Richting', 'Lot', 'Instap', 'Koers', 'Stop', 'Doel', 'Risico', 'Resultaat', '']}
          rijen={(data?.posities ?? []).map((p: Alles) => [<b>{p.markt}</b>, <Kant n={p.richting} />, getal(p.lots), prijs(p.instap), prijs(p.koers), p.stop ? prijs(p.stop) : <span className="text-neer">geen</span>, prijs(p.doel), getal(p.risico), <span className={p.winst > 0 ? 'text-op' : 'text-neer'}>{plus(p.winst)}</span>,
            p.eigen && id(p) ? <Knop bevestig={`${p.markt} nu sluiten?`} doe={async () => { await stuur(`orders/${id(p)}/sluit`); await ververs() }}>Sluiten</Knop> : <span className="text-zacht">niet van dit programma</span>])} />
      </Vlak>
      {(data?.open_orders ?? []).some((o: Alles) => o.status !== 'open') && <p className="text-let">Er is een order waarvan de uitkomst nog niet zeker is. Het programma zoekt dit uit en opent intussen niets in die markt.</p>}
    </div>
  )
}

export function Geschiedenis() {
  const { data, fout } = useData('orders', 10000)
  return <><Fout tekst={fout} /><Vlak titel="Gesloten en geweigerde orders"><Tabel leeg="Nog geen trades." kop={['Gesloten', 'Rekening', 'Markt', 'Richting', 'Strategie', 'Lot', 'Instap', 'Uitstap', 'Resultaat', 'In R', 'Beoordeling']}
    rijen={(data?.gesloten ?? []).map((o: Alles) => { const e = reden(o.evaluatie); return [<span className="whitespace-nowrap">{tijd(o.sluit_t ?? o.t)}</span>, o.rekening.split(':')[0], o.markt, <Kant n={o.richting} />, strat(o.strategie), getal(o.lots), prijs(o.instap), prijs(o.sluitprijs), o.status === 'geweigerd' ? <Merk>geweigerd</Merk> : <span className={o.resultaat > 0 ? 'text-op' : 'text-neer'}>{plus(o.resultaat)}</span>, plus(e.R), [e.reden, e.soort, e.broker].filter(Boolean).join(', ')] })} /></Vlak></>
}

const VELD: [string, string][] = [['per_trade', 'Risico per trade'], ['max_per_trade', 'Maximaal per trade'], ['max_open', 'Open risico samen'], ['max_dag', 'Dagverlies'], ['max_week', 'Weekverlies'], ['max_drawdown', 'Drawdown, automatische stop']]

export function Risico({ s }: { s: Alles }) {
  const { data: r, fout, ververs } = useData('risico', 4000)
  const [n, zet] = useState<Record<string, string>>({}), [t, zetT] = useState('')
  if (!r) return <Fout tekst={fout} />
  const v = r.meting, e = r.account?.vermogen
  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <Vlak titel="Noodstop" className="xl:col-span-2">
        {r.noodstop.aan ? <><p className="text-neer font-semibold mb-3">Nieuwe orders zijn geblokkeerd. {r.noodstop.reden}</p><Knop bevestig="Nieuwe orders weer toestaan?" doe={async () => { await stuur('noodstop_uit'); await ververs() }}>Noodstop uitzetten</Knop></>
          : <><p className="mb-3">Blokkeert direct alle nieuwe orders. Open trades houden hun stop-loss.</p><Knop soort="gevaar" doe={async () => { await stuur('noodstop', { tekst: 'Knop bij risicomanagement' }); await ververs() }}>Noodstop aanzetten</Knop></>}
      </Vlak>
      <Vlak titel="Nu gebruikt">
        {v && e ? <div className="grid gap-4">
          <Balk naam="Open risico" deel={r.open_risico / e} grens={r.grenzen.max_open} tekst={`${getal((r.open_risico / e) * 100)} van ${getal(r.grenzen.max_open * 100)}%`} />
          <Balk naam="Dagverlies" deel={v.dag} grens={r.grenzen.max_dag} tekst={`${getal(v.dag * 100)} van ${getal(r.grenzen.max_dag * 100)}%`} />
          <Balk naam="Weekverlies" deel={v.week} grens={r.grenzen.max_week} tekst={`${getal(v.week * 100)} van ${getal(r.grenzen.max_week * 100)}%`} />
          <Balk naam="Drawdown" deel={v.drawdown} grens={r.grenzen.max_drawdown} tekst={`${getal(v.drawdown * 100)} van ${getal(r.grenzen.max_drawdown * 100)}%`} />
          <p className="text-zacht text-sm">Hoogste stand {getal(v.top)}, begin van de dag {getal(v.dagstart)}, begin van de week {getal(v.weekstart)}.</p>
          {v.drawdown >= r.grenzen.max_drawdown && <div className="grid gap-2"><p className="text-let">De drawdown-grens is bereikt. Handelen kan pas weer na een nieuwe meting. Zoek eerst uit wat er misging.</p><input aria-label="Bevestiging" placeholder="Typ OPNIEUW METEN" value={t} onChange={x => zetT(x.target.value)} /><Knop doe={async () => { await stuur('nieuwe_meting', { tekst: t }); await ververs() }}>Nieuwe meting starten</Knop></div>}
        </div> : <Leeg>GEEN DATA. Er is geen rekening verbonden.</Leeg>}
      </Vlak>
      <Vlak titel="Grenzen">
        <p className="text-zacht text-sm mb-3">Je kunt grenzen strenger maken, nooit ruimer dan het maximum. Medewerkers en het taalmodel kunnen hier niet bij.</p>
        <div className="grid gap-3">{VELD.map(([k, naam]) => <label key={k} className="grid grid-cols-[minmax(0,1fr)_110px] items-center gap-3"><span>{naam}<span className="block text-zacht text-[13px]">Maximum {getal(r.plafond[k] * 100)}%</span></span><input inputMode="decimal" value={n[k] ?? getal(r.grenzen[k] * 100)} onChange={x => zet({ ...n, [k]: x.target.value })} /></label>)}</div>
        <div className="mt-4"><Knop na="Opgeslagen" disabled={!Object.keys(n).length} doe={async () => { await stuur('risico', Object.fromEntries(Object.entries(n).map(([k, w]) => [k, Number(w.replace(',', '.')) / 100]))); zet({}); await ververs() }}>Opslaan</Knop></div>
      </Vlak>
      <Vlak titel="Vaste regels" className="xl:col-span-2"><ul className="list-disc pl-5 grid md:grid-cols-2 gap-x-8 gap-y-1">
        <li>Elke trade heeft een stop-loss, die ook bij de broker staat.</li><li>Geen martingale, geen raster en nooit verdubbelen na verlies.</li><li>Hoogstens één trade per markt en geen dubbele orders.</li><li>Niet handelen als de koers ouder is dan {r.grenzen.koers_oud_s} seconden.</li><li>Niet handelen als de spread meer dan {getal(r.grenzen.spread_keer, 1)} keer normaal is.</li><li>Niet handelen binnen {r.grenzen.nieuws_minuten} minuten van belangrijk nieuws.</li><li>Hoogstens {r.grenzen.max_trades_per_dag} trades in 24 uur.</li><li>Echte rekeningen worden bij elke order geweigerd.</li></ul></Vlak>
      <Vlak titel="Meldingen" className="xl:col-span-2"><Tabel leeg="Nog geen meldingen." kop={['Tijd', 'Soort', 'Melding']} rijen={r.laatste.map((x: Alles) => [<span className="whitespace-nowrap">{tijd(x.t)}</span>, x.soort, x.tekst])} />{s.modus === 'analyse' && <p className="text-zacht mt-3">De stand is alleen analyse: er gaan geen orders uit.</p>}</Vlak>
    </div>
  )
}

export function Prestaties() {
  const { data: d, fout } = useData('prestaties', 15000)
  if (!d) return <Fout tekst={fout} />
  return (
    <div className="grid gap-4">
      {([['papier', 'Papier'], ['mt5demo', 'MT5-demo']] as const).map(([k, naam]) => { const x = d[k]; return (
        <Vlak key={k} titel={naam} rechts={x.trades < d.genoeg && <Merk soort="let">Te weinig trades voor een conclusie</Merk>}>
          {!x.trades ? <Leeg>Nog geen gesloten trades.</Leeg> : <>
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-4 mb-4"><Cijfer naam="Trades" waarde={x.trades} /><Cijfer naam="Resultaat" waarde={plus(x.winst)} kant={Math.sign(x.winst)} /><Cijfer naam="Winrate" waarde={getal(x.winrate, 1) + '%'} /><Cijfer naam="Profit factor" waarde={getal(x.profit_factor)} /><Cijfer naam="Gemiddeld per trade" waarde={plus(x.gemiddeld_R) + 'R'} uitleg="R = het risico van de trade" /></div>
            <Lijn naam="Resultaat opgeteld" punten={x.lijn.map((p: number[]) => ({ x: tijd(p[0]), y: p[1] }))} />
          </>}
        </Vlak>) })}
      <Vlak titel="Kandidaten op verse koersen">
        <p className="text-zacht mb-3 max-w-[75ch]">Zo doen de strategieën het op koersen van na het onderzoek (vanaf 19 december 2026). Dit is de eerlijkste meting, want deze koersen kende niemand.</p>
        <Tabel leeg="Nog niet gemeten. Dit begint na een week aan nieuwe MT5-koersen, bij het eerstvolgende onderzoek." kop={['Strategie', 'Markt', 'Trades', 'Per maand', 'Gemiddeld']} rijen={(d.nameting.uitkomst ?? []).map((x: Alles) => [strat(x.strategie), x.markt, x.trades, plus(x.maand_pct) + '%', plus(x.expectancy_R) + 'R'])} />
      </Vlak>
    </div>
  )
}
