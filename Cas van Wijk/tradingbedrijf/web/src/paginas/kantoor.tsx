import { useState } from 'react'
import { type Alles, getal, plus, prijs, tijd, useData, useLive } from '../api'
import { Balk, Besluit, Cijfer, Fout, Leeg, Merk, Tabel, Vlak } from '../ui'

export function Dashboard({ s }: { s: Alles }) {
  const { data: m } = useData('markten', 5000)
  const { data: r } = useData('risico', 5000)
  const a = s.account, v = s.meting
  const o = s.onderzoek, som = Object.values(o as Record<string, number>).reduce((x, y) => x + y, 0)
  return (
    <div className="grid gap-4 xl:grid-cols-3">
      <Vlak titel="Rekening" className="xl:col-span-2" rechts={<Merk soort="goud">{s.rekening === 'papier' ? 'Papier' : 'MT5-demo'}</Merk>}>
        {a ? (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <Cijfer naam="Vermogen" waarde={`${getal(a.vermogen)} ${a.valuta}`} />
            <Cijfer naam="Open resultaat" waarde={plus(a.winst_open)} kant={Math.sign(a.winst_open)} uitleg={`${s.open} trades open`} />
            <Cijfer naam="Vrije marge" waarde={getal(a.vrije_marge)} />
            <Cijfer naam="Drawdown" waarde={v ? getal(v.drawdown * 100) + '%' : '–'} uitleg="Automatische stop bij 5%" />
          </div>
        ) : <Leeg>NIET VERBONDEN. {s.mt5.reden || 'MetaTrader 5 is niet verbonden'}. Open MetaTrader 5, log in op je demo en kijk bij <a className="text-goud underline" href="#verbindingen">Brokerverbindingen</a>.</Leeg>}
      </Vlak>
      <Vlak titel="Risico">
        {v && r ? <div className="grid gap-3">
          <Balk naam="Vandaag" deel={v.dag} grens={r.grenzen.max_dag} tekst={`${getal(v.dag * 100)} van ${getal(r.grenzen.max_dag * 100)}%`} />
          <Balk naam="Deze week" deel={v.week} grens={r.grenzen.max_week} tekst={`${getal(v.week * 100)} van ${getal(r.grenzen.max_week * 100)}%`} />
          <Balk naam="Drawdown" deel={v.drawdown} grens={r.grenzen.max_drawdown} tekst={`${getal(v.drawdown * 100)} van ${getal(r.grenzen.max_drawdown * 100)}%`} />
        </div> : <Leeg>GEEN DATA. Verlies wordt gemeten zodra er een rekening is.</Leeg>}
      </Vlak>
      <Vlak titel="Markten" className="xl:col-span-2">
        <Tabel leeg="Laden…" kop={['Markt', 'Bied', 'Laat', 'Koers', 'Laatste besluit']} rijen={(m ?? []).map((x: Alles) => [
          <a className="font-medium underline decoration-lijn underline-offset-4" href="#grafieken">{x.markt}</a>, x.koers ? prijs(x.koers.bied) : '–', x.koers ? prijs(x.koers.laat) : '–',
          <KoersStand x={x} verbonden={s.mt5.verbonden} />, x.laatste ? <span className="flex gap-2 items-center"><Besluit b={x.laatste.besluit} /><span className="text-zacht whitespace-nowrap">{tijd(x.laatste.t)}</span></span> : <span className="text-zacht">nog geen</span>])} />
      </Vlak>
      <Vlak titel="Onderzoek">
        <Cijfer naam="Strategieën getest" waarde={getal(som, 0)} uitleg="Elke combinatie van strategie, markt en filter" />
        <ul className="mt-3 grid gap-1">
          <li className="flex justify-between"><span>Goedgekeurd</span><b className="text-op">{o.GOEDGEKEURD ?? 0}</b></li>
          <li className="flex justify-between"><span>Kandidaat, alleen papier en demo</span><b className="text-goud">{o.KANDIDAAT ?? 0}</b></li>
          <li className="flex justify-between"><span>Afgekeurd</span><b>{(o.AFGEKEURD ?? 0) + (o['AFGEKEURD IN EINDTEST'] ?? 0)}</b></li>
        </ul>
      </Vlak>
      <Vlak titel="Laatste besluiten van Emy" className="xl:col-span-2">
        <Tabel leeg="Nog geen analyses gedraaid." kop={['Tijd', 'Markt', 'Besluit', 'Reden']} rijen={s.besluiten.map((b: Alles) => [<span className="whitespace-nowrap">{tijd(b.t)}</span>, b.markt, <Besluit b={b.besluit} />, b.reden])} />
      </Vlak>
      <Vlak titel="Verbindingen">
        <ul className="grid gap-2">
          <Verb naam="MetaTrader 5" goed={s.mt5.verbonden} tekst={s.mt5.account?.broker ?? s.mt5.reden} />
          <Verb naam="Lokaal taalmodel" goed={!!s.taalmodel.model} tekst={s.taalmodel.model ?? s.taalmodel.reden} />
          {Object.entries(s.bronnen as Record<string, Alles>).map(([k, b]) => <Verb key={k} naam={{ kalender: 'Economische kalender', rentes: 'Amerikaanse rentes', angst: 'Fear & Greed (crypto)', nieuws: 'Nieuws' }[k] ?? k} goed={!!b.t && !b.fout} tekst={b.t ? 'Bijgewerkt ' + tijd(b.t) : 'Niet opgehaald'} />)}
        </ul>
        {Object.keys(s.fouten).length > 0 && <div className="mt-3 text-sm text-let">{Object.entries(s.fouten as Record<string, string>).map(([k, f]) => <p key={k}>{k}: {f}</p>)}</div>}
      </Vlak>
    </div>
  )
}

export const KoersStand = ({ x, verbonden }: { x: Alles; verbonden: boolean }) =>
  !verbonden ? <Merk soort="fout">NIET VERBONDEN</Merk> : !x.symbool ? <Merk soort="rust">NIET BIJ BROKER</Merk> : !x.koers ? <Merk soort="rust">GEEN DATA</Merk> : x.koers.leeftijd < 30 ? <Merk soort="goed">LIVE</Merk> : <Merk soort="let">STAAT STIL</Merk>

const Verb = ({ naam, goed, tekst }: { naam: string; goed: boolean; tekst: string }) => (
  <li className="flex items-start justify-between gap-3"><span className="min-w-0">{naam}<span className="block text-zacht text-[13px] break-words">{tekst}</span></span><Merk soort={goed ? 'goed' : 'fout'}>{goed ? 'VERBONDEN' : 'NIET VERBONDEN'}</Merk></li>
)

const KAMERS: [string, string[]][] = [
  ['Directie en risico', ['emy', 'risk', 'portefeuille', 'uitvoering', 'kwaliteit']], ['Marktspecialisten', ['xauusd', 'forex', 'crypto', 'index']],
  ['Analyse', ['technisch', 'smc', 'price_action', 'scalping', 'fundamenteel', 'macro', 'nieuws', 'sentiment']], ['Debat', ['bull', 'bear']],
  ['Onderzoek en opleiding', ['quant', 'ml', 'strategie', 'backtest', 'opleiding']],
]

export function Kantoor({ s }: { s: Alles }) {
  const { data, fout, ververs } = useData('medewerkers', 4000)
  const [nu, zet] = useState<Record<string, { taak: string; markt: string; t: number }>>({})
  useLive((soort, d) => {
    if (soort !== 'taak') return
    zet(x => ({ ...x, [d.wie]: { ...d, t: Date.now() } }))
    setTimeout(() => { zet(x => (x[d.wie] && Date.now() - x[d.wie].t >= 1400 ? Object.fromEntries(Object.entries(x).filter(([k]) => k !== d.wie)) : x)); ververs() }, 1500)
  })
  const wie = Object.fromEntries((data ?? []).map((m: Alles) => [m.id, m]))
  return (
    <>
      <Fout tekst={fout} />
      <p className="text-zacht mb-4 max-w-[75ch]">Een plek licht op zodra die medewerker echt een taak begint. {s.mt5.verbonden ? `Analyses draaien elke ${s.opties.analyse_minuten} minuten.` : 'Zonder MetaTrader 5 draaien er geen automatische analyses, dus het meeste personeel is dan inactief.'}</p>
      <div className="grid gap-4 lg:grid-cols-2">
        {KAMERS.map(([naam, leden]) => (
          <section key={naam} className={`border border-lijn rounded-lg p-4 bg-vlak ${leden.length > 5 ? 'lg:col-span-2' : ''}`}>
            <h2 className="font-semibold mb-3">{naam}</h2>
            <div className="grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-3">
              {leden.map(id => {
                const m = wie[id], b = nu[id] ?? m?.bezig
                return (
                  <a key={id} href={'#medewerkers/' + id} className={`rounded-md border p-3 min-h-28 flex flex-col gap-1 transition-colors ${b ? 'border-goud bg-goud/10' : 'border-lijn bg-nacht hover:border-zacht'}`}>
                    <span className="font-medium leading-tight hyphens-auto break-words">{m?.naam ?? '…'}</span>
                    <span className={`text-[13px] font-medium ${b ? 'text-goud' : 'text-zacht'}`}>{b ? 'ACTIEF' : 'INACTIEF'}</span>
                    <span className="text-[13px] text-zacht mt-auto">{b ? `${b.taak} ${b.markt}` : m?.laatst ? 'Laatste taak ' + tijd(m.laatst) : 'Nog geen taak gedaan'}</span>
                  </a>
                )
              })}
            </div>
          </section>
        ))}
      </div>
    </>
  )
}

export function Medewerkers() {
  const { data, fout } = useData('medewerkers', 8000)
  const [wie, zet] = useState(location.hash.split('/')[1] || 'emy')
  const { data: d } = useData('medewerkers/' + wie, 8000)
  const m = (data ?? []).find((x: Alles) => x.id === wie)
  return (
    <div className="grid gap-4 lg:grid-cols-[260px_minmax(0,1fr)]">
      <Fout tekst={fout} />
      <div className="lg:hidden"><label className="text-zacht text-sm" htmlFor="kies">Medewerker</label><select id="kies" value={wie} onChange={e => zet(e.target.value)}>{(data ?? []).map((x: Alles) => <option key={x.id} value={x.id}>{x.naam}</option>)}</select></div>
      <ul className="max-lg:hidden grid content-start">{(data ?? []).map((x: Alles) => <li key={x.id}><button type="button" aria-pressed={x.id === wie} onClick={() => zet(x.id)} className={`w-full text-left rounded-md px-3 py-1.5 flex justify-between gap-2 ${x.id === wie ? 'bg-vlak2 text-goud font-medium' : 'hover:bg-vlak'}`}><span>{x.naam}</span><span className="text-zacht">{x.taken_gedaan}</span></button></li>)}</ul>
      {m && <div className="grid gap-4 min-w-0 content-start">
        <Vlak titel={m.naam} rechts={<Merk soort={m.stand === 'ACTIEF' ? 'goud' : 'rust'}>{m.stand}</Merk>}>
          <p className="mb-4 max-w-[70ch]">{m.omschrijving}</p>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
            <Cijfer naam="Taken uitgevoerd" waarde={getal(m.taken_gedaan, 0)} uitleg={`${m.mislukt} mislukt`} />
            <Cijfer naam="Gemiddelde duur" waarde={m.duur === null ? '–' : getal(m.duur) + ' s'} />
            <Cijfer naam="Richting goed" waarde={m.richting_gemeten ? `${m.richting_goed} van ${m.richting_gemeten}` : 'Niet gemeten'} uitleg={m.richting_gemeten ? `Zeker boven ${getal(m.richting_ondergrens * 100, 0)}%; 50% is toeval` : 'Alleen bij verse koersen'} />
            <Cijfer naam="Fouten in dossier" waarde={getal(m.fouten, 0)} />
          </div>
          <dl className="grid sm:grid-cols-3 gap-4 text-sm">{[['Taken', m.taken], ['Kennis', m.kennis], ['Toegang', m.toegang]].map(([k, v]) => <div key={k as string}><dt className="text-zacht">{k}</dt><dd>{(v as string[]).join(', ')}</dd></div>)}</dl>
        </Vlak>
        <Vlak titel="Opleiding"><Niveaus n={m.niveaus} /></Vlak>
        <Vlak titel="Activiteiten"><Tabel leeg="Nog geen taken uitgevoerd." kop={['Tijd', 'Taak', 'Markt', 'Uitkomst']} rijen={(d?.taken ?? []).slice(0, 25).map((t: Alles) => [<span className="whitespace-nowrap">{tijd(t.begin)}</span>, t.taak, t.markt, t.fout ? <span className="text-neer">{t.fout}</span> : t.uitkomst])} /></Vlak>
        <Vlak titel="Fouten"><Tabel leeg="Geen fouten vastgelegd." kop={['Tijd', 'Soort', 'Wat']} rijen={(d?.fouten ?? []).map((t: Alles) => [<span className="whitespace-nowrap">{tijd(t.t)}</span>, t.soort, t.tekst])} /></Vlak>
        <Vlak titel="Voorspelde richting"><Tabel leeg="Deze medewerker heeft nog geen richting voorspeld." kop={['Tijd', 'Markt', 'Richting', 'Van', 'Naar', 'Uitkomst']} rijen={(d?.voorspellingen ?? []).map((t: Alles) => [tijd(t.t), t.markt, t.richting > 0 ? 'omhoog' : 'omlaag', prijs(t.prijs), prijs(t.eindprijs), t.goed === null ? 'loopt nog' : t.goed < 0 ? 'niet op tijd gemeten' : t.goed ? <span className="text-op">goed</span> : <span className="text-neer">fout</span>])} /></Vlak>
      </div>}
    </div>
  )
}

export const Niveaus = ({ n }: { n: Record<string, Alles> }) => (
  <ul className="grid sm:grid-cols-2 gap-x-8 gap-y-2">{Object.entries(n).map(([k, v]) => <li key={k} className="flex items-center justify-between gap-3"><span>{v.naam}</span>{v.niveau === null ? <Merk>NIET GETOETST</Merk> : <span className={v.niveau >= 4 ? 'text-op' : v.niveau >= 2 ? 'text-goud' : 'text-neer'}>{'●'.repeat(v.niveau)}<span className="text-lijn">{'●'.repeat(5 - v.niveau)}</span> {v.niveau} van 5</span>}</li>)}</ul>
)
