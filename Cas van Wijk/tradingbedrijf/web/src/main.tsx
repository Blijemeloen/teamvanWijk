import { type ComponentType, StrictMode, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { getal, live, stuur, tijd, useData, useLive } from './api'
import { Fout, Knop, Merk } from './ui'
import { Dashboard, Kantoor, Medewerkers } from './paginas/kantoor'
import { Analyses, Debat, Grafieken, Markten, Voorstellen } from './paginas/markt'
import { Geschiedenis, Posities, Prestaties, Risico } from './paginas/handel'
import { Backtesting, Onderzoek, Strategieen } from './paginas/onderzoek'
import { Brein, Kalender, Nieuws, Opleidingen } from './paginas/kennis'
import { Instellingen, Logboek, Verbindingen } from './paginas/systeem'
import './stijl.css'

type P = ComponentType<{ s: any }>
const PAGINAS: [string, string, string, P][] = [
  ['Kantoor', 'dashboard', 'Dashboard', Dashboard], ['Kantoor', 'kantoor', 'AI-kantoor', Kantoor], ['Kantoor', 'medewerkers', 'Medewerkers', Medewerkers],
  ['Markt', 'markten', 'Live markten', Markten], ['Markt', 'grafieken', 'Grafieken', Grafieken], ['Markt', 'analyses', 'Marktanalyses', Analyses], ['Markt', 'debat', 'Bull versus Bear', Debat],
  ['Handel', 'voorstellen', 'Handelsvoorstellen', Voorstellen], ['Handel', 'posities', 'Open posities', Posities], ['Handel', 'geschiedenis', 'Handelsgeschiedenis', Geschiedenis],
  ['Onderzoek', 'strategieen', 'Strategiecentrum', Strategieen], ['Onderzoek', 'backtesting', 'Backtesting', Backtesting], ['Onderzoek', 'onderzoek', 'Onderzoekscentrum', Onderzoek],
  ['Handel', 'risico', 'Risicomanagement', Risico],
  ['Kennis', 'brein', 'AI-brein', Brein], ['Kennis', 'opleidingen', 'Opleidingen', Opleidingen], ['Kennis', 'kalender', 'Economische kalender', Kalender], ['Kennis', 'nieuws', 'Nieuwscentrum', Nieuws],
  ['Systeem', 'verbindingen', 'Brokerverbindingen', Verbindingen], ['Systeem', 'instellingen', 'Systeeminstellingen', Instellingen], ['Systeem', 'logboek', 'Activiteitenlogboek', Logboek],
  ['Handel', 'prestaties', 'Prestatieanalyse', Prestaties],
]
const GROEPEN = ['Kantoor', 'Markt', 'Handel', 'Onderzoek', 'Kennis', 'Systeem']

function App() {
  const lees = () => location.hash.slice(1).split('/')[0] || 'dashboard'
  const [pad, zet] = useState(lees)
  const [menu, zetMenu] = useState(false)
  const [aan, zetAan] = useState(live)
  const { data: s, fout, ververs } = useData('stand', 4000)
  useLive((soort, d) => { if (soort === 'live') zetAan(d); if (soort === 'noodstop') ververs() })
  useEffect(() => {
    const f = () => { zet(lees()); zetMenu(false); scrollTo(0, 0) }
    addEventListener('hashchange', f)
    return () => removeEventListener('hashchange', f)
  }, [])
  const p = PAGINAS.find(x => x[1] === pad) ?? PAGINAS[0]
  useEffect(() => { document.title = p[2] + ' · Team van Wijk' }, [p])
  const Pagina = p[3], stop = s?.noodstop?.aan
  return (
    <div className="lg:grid lg:grid-cols-[232px_minmax(0,1fr)] min-h-screen">
      <nav aria-label="Pagina's" className={`${menu ? 'block' : 'hidden'} lg:block bg-vlak border-r border-lijn lg:h-screen lg:sticky lg:top-0 overflow-y-auto p-3 max-lg:pt-20`}>
        <div className="hidden lg:block px-2 pt-2 pb-4 text-goud font-bold text-lg tracking-wide">TEAM VAN WIJK</div>
        {GROEPEN.map(g => (
          <div key={g} className="mb-3">
            <div className="px-2 text-zacht text-[13px]">{g}</div>
            {PAGINAS.filter(x => x[0] === g).map(([, id, naam]) => (
              <a key={id} href={'#' + id} aria-current={id === p[1] ? 'page' : undefined} className={`block rounded-md px-2 py-1.5 max-lg:py-2.5 ${id === p[1] ? 'bg-vlak2 text-goud font-medium' : 'hover:bg-vlak2'}`}>{naam}</a>
            ))}
          </div>
        ))}
      </nav>
      <div className="min-w-0">
        <header className="sticky top-0 z-10 bg-nacht/95 border-b border-lijn px-4 py-2.5 flex flex-wrap items-center gap-x-3 gap-y-2">
          <button type="button" className="lg:hidden border border-lijn rounded-md px-3 min-h-10" aria-expanded={menu} onClick={() => { zetMenu(!menu); scrollTo(0, 0) }}>Menu</button>
          <h1 className="font-semibold text-lg mr-auto">{p[2]}</h1>
          {s && !fout ? <>
            <Merk soort={s.mt5.verbonden ? 'goed' : 'fout'}>{s.mt5.verbonden ? 'MT5 VERBONDEN' : 'MT5 NIET VERBONDEN'}</Merk>
            <Merk soort="goud">{s.modus === 'analyse' ? 'ALLEEN ANALYSE' : s.rekening === 'papier' ? 'PAPIER' : 'MT5-DEMO'}</Merk>
            <span className="max-sm:hidden"><Merk>LIVE VERGRENDELD</Merk></span>
            {stop ? <Merk soort="fout">NOODSTOP AAN</Merk> : <Knop soort="gevaar" doe={async () => { await stuur('noodstop', { tekst: 'Knop in het dashboard' }); await ververs() }}>Noodstop</Knop>}
          </> : <Merk soort="fout">{fout ? 'PROGRAMMA NIET BEREIKBAAR' : 'LADEN'}</Merk>}
        </header>
        <main className="p-4 max-w-[1500px]">
          <Fout tekst={fout} />
          {s?.mt5?.account?.broker?.startsWith('TEST') && <p className="text-let border border-let/40 rounded-md px-3 py-2 mb-3">TECHNISCHE TEST met een nagemaakte MetaTrader. Alle koersen en trades op dit scherm zijn testgegevens.</p>}
          {s && !aan && !fout && <p className="text-let mb-3 text-sm">Live verbinding wordt hersteld. Cijfers worden nog wel elke paar seconden opgehaald.</p>}
          {s && <Pagina key={p[1]} s={s} />}
          {s && <p className="text-zacht text-[13px] mt-6">Versie {s.versie}. Bijgewerkt {tijd(s.nu)}. {s.account && `Vermogen ${getal(s.account.vermogen)} ${s.account.valuta}.`} Geen financieel advies.</p>}
        </main>
      </div>
    </div>
  )
}

createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>)
