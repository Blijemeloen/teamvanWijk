import { useState } from 'react'
import { type Alles, getal, stuur, tijd, useData } from '../api'
import { Cijfer, Fout, Knop, Leeg, Merk, Tabel, Vlak } from '../ui'

const OLLAMA = 'https://ollama.com/download'

export function Verbindingen({ s }: { s: Alles }) {
  const a = s.mt5.account, { data: k } = useData('koppelingen', 8000)
  const [login, zet] = useState(''), [al, zetAl] = useState({ symbool: '', kant: 'buy', stop: '' })
  const alpaca = k?.find((x: Alles) => x.id === 'alpaca')
  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <Vlak titel="MetaTrader 5" rechts={<Merk soort={s.mt5.verbonden ? 'goed' : 'fout'}>{s.mt5.verbonden ? 'VERBONDEN' : 'NIET VERBONDEN'}</Merk>}>
        {a ? <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
          <Cijfer naam="Broker" waarde={<span className="text-base">{a.broker}</span>} uitleg={a.server} /><Cijfer naam="Soort rekening" waarde={<Merk soort={a.demo ? 'goed' : 'fout'}>{a.soort.toUpperCase()}</Merk>} uitleg={a.demo ? '' : 'Orders zijn hier geblokkeerd'} /><Cijfer naam="Nummer" waarde={<span className="text-base">{a.login}</span>} />
          <Cijfer naam="Balans" waarde={getal(a.balans)} uitleg={a.valuta} /><Cijfer naam="Vermogen" waarde={getal(a.vermogen)} /><Cijfer naam="Vrije marge" waarde={getal(a.vrije_marge)} uitleg={`Hefboom 1:${a.hefboom}`} />
        </div> : <><p className="text-neer mb-3">{s.mt5.reden || 'Geen verbinding'}</p><ol className="list-decimal pl-5 grid gap-1"><li>Installeer MetaTrader 5 van BlackBull Markets.</li><li>Log daar in op een aparte demorekening, niet die van tactiek 1.3.</li><li>Laat MetaTrader open staan. Dit programma verbindt vanzelf, zonder je wachtwoord.</li><li>Heb je meer MetaTraders? Vul het pad in bij Systeeminstellingen.</li></ol></>}
      </Vlak>
      <Vlak titel="Stand">
        <div className="grid gap-4">
          <div className="flex flex-wrap items-center justify-between gap-3"><span><b>1. Alleen analyse</b><span className="block text-zacht text-sm">Er gaan geen orders uit.</span></span>{s.modus === 'analyse' ? <Merk soort="goud">NU ACTIEF</Merk> : <Knop doe={() => stuur('modus', { modus: 'analyse' })}>Kiezen</Knop>}</div>
          <div className="flex flex-wrap items-center justify-between gap-3"><span><b>2a. Papier</b><span className="block text-zacht text-sm">Oefentrades in dit programma, op echte koersen.</span></span>{s.modus === 'demo' && s.rekening === 'papier' ? <Merk soort="goud">NU ACTIEF</Merk> : <Knop doe={() => stuur('modus', { modus: 'demo', rekening: 'papier' })}>Kiezen</Knop>}</div>
          <div className="grid gap-2"><div className="flex justify-between gap-3"><span><b>2b. MT5-demo</b><span className="block text-zacht text-sm">Orders op de demorekening die nu is ingelogd. Typ het nummer van die rekening om hem vrij te geven.</span></span>{s.modus === 'demo' && s.rekening === 'mt5demo' && <Merk soort="goud">NU ACTIEF</Merk>}</div>
            {!(s.modus === 'demo' && s.rekening === 'mt5demo') && <div className="flex flex-wrap gap-2"><input className="!w-44" inputMode="numeric" aria-label="Nummer van je demorekening" placeholder="Rekeningnummer" value={login} onChange={e => zet(e.target.value)} /><Knop disabled={!s.mt5.verbonden || !login} doe={() => stuur('modus', { modus: 'demo', rekening: 'mt5demo', login })}>Vrijgeven</Knop></div>}</div>
          <div className="flex items-center justify-between gap-3"><span><b>3. Live</b><span className="block text-zacht text-sm">Zit niet in dit programma. Een echte rekening wordt bij elke order geweigerd.</span></span><Merk soort="fout">VERGRENDELD</Merk></div>
        </div>
      </Vlak>
      <Vlak titel="Namen bij je broker"><Tabel leeg="Bekend zodra MetaTrader 5 verbonden is." kop={['Markt', 'Naam bij broker']} rijen={Object.entries(s.mt5.symbolen).map(([m, n]) => [m, (n as string) ?? <span className="text-let">niet gevonden</span>])} /></Vlak>
      <Vlak titel="Alpaca (Amerikaanse aandelen, papier)" rechts={alpaca && <Merk soort={alpaca.stand === 'WERKT' ? 'goed' : 'fout'}>{alpaca.stand === 'WERKT' ? 'VERBONDEN' : 'NIET VERBONDEN'}</Merk>}>
        <p className="text-zacht mb-3">Staat los van MetaTrader. {alpaca?.laatst?.tekst}</p>
        {alpaca?.stand === 'WERKT' ? <div className="grid gap-3"><div className="grid grid-cols-3 gap-2"><input aria-label="Aandeel" placeholder="SPY" value={al.symbool} onChange={e => zetAl({ ...al, symbool: e.target.value.toUpperCase() })} /><select aria-label="Richting" value={al.kant} onChange={e => zetAl({ ...al, kant: e.target.value })}><option value="buy">Koop</option><option value="sell">Verkoop</option></select><input aria-label="Stop-loss" placeholder="Stop-loss" inputMode="decimal" value={al.stop} onChange={e => zetAl({ ...al, stop: e.target.value })} /></div><Knop na="Order verstuurd" bevestig={`Papieren order in ${al.symbool} versturen?`} disabled={!al.symbool || !Number(al.stop.replace(',', '.'))} doe={() => stuur('alpaca_order', { ...al, stop: Number(al.stop.replace(',', '.')) })}>Papieren order</Knop><p className="text-zacht text-sm">Het aantal aandelen volgt uit het risico per trade. Het doel is twee keer het risico.</p></div> : <p>Vul de sleutels in bij <a className="text-goud underline" href="#instellingen">Systeeminstellingen</a> en test Alpaca bij het Onderzoekscentrum.</p>}
      </Vlak>
    </div>
  )
}

const OPTIE: [string, string, string][] = [['analyse_aan', 'Automatisch analyseren', 'Doorloopt de procedure voor elke markt met een live koers.'], ['onderzoek_aan', 'Automatisch onderzoek', 'Doet elk uur vier nieuwe onderzoeken met lage prioriteit.'], ['toetsen_aan', 'Automatisch toetsen', 'Toetst elk uur een medewerker met het taalmodel.'], ['debat_met_model', 'Debat laten uitschrijven', 'Het taalmodel schrijft elke analyse uit. Dit is traag zonder sterke videokaart.'], ['meestarten', 'Meestarten met Windows', 'Het kantoor start op de achtergrond zodra je inlogt op de computer.'], ['telefoon', 'Telefoon toestaan', 'Kijken en noodstop op je telefoon, op hetzelfde netwerk. Werkt na opnieuw starten.']]

export function Instellingen({ s }: { s: Alles }) {
  const { data: d, fout, ververs } = useData('instellingen', 0)
  const [n, zet] = useState<Record<string, string>>({})
  if (!d) return <Fout tekst={fout} />
  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <Vlak titel="Werking"><div className="grid gap-4">
        {OPTIE.map(([k, naam, uitleg]) => <label key={k} className="flex gap-3"><input type="checkbox" className="mt-0.5 shrink-0" checked={d.opties[k]} onChange={async e => { await stuur('opties', { [k]: e.target.checked }); ververs() }} /><span>{naam}<span className="block text-zacht text-sm">{uitleg}</span></span></label>)}
        <label className="flex items-center gap-3">Analyse elke<select className="!w-auto" value={d.opties.analyse_minuten} onChange={async e => { await stuur('opties', { analyse_minuten: Number(e.target.value) }); ververs() }}>{[5, 15, 30, 60].map(x => <option key={x} value={x}>{x} minuten</option>)}</select></label>
        <label className="flex flex-wrap items-center gap-3">Startbedrag papier<select className="!w-auto" value={d.papier_start} onChange={async e => { try { await stuur('papier_start', { bedrag: Number(e.target.value) }) } catch (x) { alert((x as Error).message) } ververs() }}>{[10000, 25000, 50000, 100000].map(x => <option key={x} value={x}>{getal(x, 0)}</option>)}</select></label>
        {d.telefoon && <p className="text-sm break-all">Adres voor je telefoon: <code>{d.telefoon}</code><span className="block text-let">Dit adres is een sleutel. Deel het niet.</span></p>}
      </div></Vlak>
      <Vlak titel="Taalmodel (Ollama)" rechts={<Merk soort={s.taalmodel.model ? 'goed' : 'fout'}>{s.taalmodel.model ? 'VERBONDEN' : 'NIET VERBONDEN'}</Merk>}>
        <p className="mb-2">{s.taalmodel.model ? `In gebruik: ${s.taalmodel.model}.` : s.taalmodel.reden + '.'} Passend bij deze computer: <b>{s.taalmodel.aanbevolen}</b>.</p>
        <p className="text-zacht text-sm">Nog niet geïnstalleerd? Haal Ollama op via <a className="underline" href={OLLAMA} target="_blank" rel="noreferrer">ollama.com</a> en typ daarna in een opdrachtvenster <code>ollama pull {s.taalmodel.aanbevolen}</code> en <code>ollama pull nomic-embed-text</code>.</p>
      </Vlak>
      <Vlak titel="Verbindingsgegevens" className="xl:col-span-2">
        {d.sleutels.length ? <><p className="text-zacht mb-4">Blijft op deze computer, in een apart bestand buiten de programmamap. Vul hier nooit je MetaTrader-wachtwoord in; dat is niet nodig.</p>
          <div className="grid md:grid-cols-2 gap-4">{d.sleutels.map((x: Alles) => <label key={x.naam} className="grid gap-1"><span>{x.uitleg} {x.geheim && x.ingevuld && <Merk soort="goed">ingevuld</Merk>}</span><input type={x.geheim ? 'password' : 'text'} autoComplete="off" placeholder={x.geheim && x.ingevuld ? 'Laat leeg om te houden' : x.naam} value={n[x.naam] ?? x.waarde} onChange={e => zet({ ...n, [x.naam]: e.target.value })} /></label>)}</div>
          <div className="mt-4"><Knop na="Opgeslagen" disabled={!Object.keys(n).length} doe={async () => { await stuur('sleutels', n); zet({}); await ververs() }}>Opslaan</Knop></div></> : <Leeg>Alleen te zien op de computer zelf.</Leeg>}
      </Vlak>
      <Vlak titel="Back-ups" className="xl:col-span-2"><p className="mb-3">Elke dag automatisch, de laatste veertien blijven bewaard. {d.map && <>Map: <code className="break-all">{d.map}</code></>}</p><ul className="mb-3 text-sm text-zacht">{d.backups.map((b: string) => <li key={b}>{b}</li>)}</ul><Knop na="Back-up gemaakt" doe={async () => { await stuur('backup'); await ververs() }}>Nu een back-up maken</Knop></Vlak>
    </div>
  )
}

export function Logboek() {
  const [soort, zet] = useState('')
  const { data, fout } = useData('logboek?soort=' + soort, 5000)
  return <div className="grid gap-4"><Fout tekst={fout} /><label className="flex items-center gap-2"><span className="text-zacht">Soort</span><select className="!w-auto" value={soort} onChange={e => zet(e.target.value)}><option value="">Alles</option>{['besluit', 'order', 'risico', 'noodstop', 'geblokkeerd', 'verbinding', 'bron', 'koppeling', 'instelling', 'stand', 'systeem', 'fout'].map(x => <option key={x}>{x}</option>)}</select></label>
    <Vlak><Tabel leeg="Nog niets vastgelegd." kop={['Tijd', 'Soort', 'Wie', 'Wat']} rijen={(data ?? []).map((x: Alles) => [<span className="whitespace-nowrap">{tijd(x.t)}</span>, x.soort, x.wie, x.tekst])} /></Vlak></div>
}
