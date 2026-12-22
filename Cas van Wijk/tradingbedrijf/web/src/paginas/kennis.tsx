import { useState } from 'react'
import { type Alles, getal, haal, plus, stuur, tijd, useData } from '../api'
import { Cijfer, Fout, Knop, Leeg, Lijn, Merk, Tabel, Vlak } from '../ui'
import { Niveaus } from './kantoor'
import { Koppen } from './markt'

const STAND: Record<string, 'goed' | 'let' | 'rust'> = { gecontroleerd: 'goed', nieuw: 'let', verouderd: 'rust' }

export function Brein() {
  const { data: d, fout, ververs } = useData('brein', 15000)
  const [q, zetQ] = useState(''), [r, zetR] = useState<Alles[] | null>(null), [h, zetH] = useState('')
  if (!d) return <Fout tekst={fout} />
  const soort = (x: Alles) => d.soorten[x.soort]
  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <Vlak titel="Wat het brein heeft" className="xl:col-span-2">
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <Cijfer naam="Opgeslagen informatie" waarde={d.informatie} uitleg="Teksten met bron en datum" /><Cijfer naam="Onderzoeksresultaten" waarde={d.onderzoek} uitleg="Uit eigen tests, ook afgekeurd" /><Cijfer naam="Onbewezen hypotheses" waarde={d.hypothese} /><Cijfer naam="Getrainde modellen" waarde={d.modellen.length} uitleg="Machine learning, geen taalmodel" /><Cijfer naam="Verouderd" waarde={d.verouderd} />
        </div>
        <p className="text-zacht mt-4 max-w-[80ch]">Informatie opslaan is geen training: het taalmodel wordt er niet slimmer van. Het kan de tekst alleen terugvinden. {d.vectoren ? `${d.vectoren} stukken zijn ook op betekenis te vinden.` : 'Zoeken gaat nu alleen op woorden; voor zoeken op betekenis is het Ollama-model nomic-embed-text nodig.'}</p>
      </Vlak>
      <Vlak titel="Zoeken">
        <form className="flex gap-2" onSubmit={async e => { e.preventDefault(); if (q.trim()) zetR(await haal('brein/zoek?q=' + encodeURIComponent(q))) }}><input aria-label="Zoekvraag" value={q} onChange={e => zetQ(e.target.value)} placeholder="Bijvoorbeeld: orderblock" /><button className="rounded-md border border-goud bg-goud text-nacht font-medium px-4">Zoek</button></form>
        {r && (r.length ? <ul className="mt-4 grid gap-3">{r.map(x => <li key={x.id}><b>{x.titel}</b><p className="text-sm">{x.tekst.slice(0, 260)}</p><span className="text-zacht text-[13px]">{soort(x)}, {x.bron}, {x.gepubliceerd ?? 'geen datum'}</span></li>)}</ul> : <Leeg>Niets gevonden.</Leeg>)}
      </Vlak>
      <Vlak titel="Hypothese toevoegen"><p className="text-zacht mb-3">Een idee blijft onbewezen tot het getest is.</p><textarea rows={3} aria-label="Hypothese" value={h} onChange={e => zetH(e.target.value)} /><div className="mt-3"><Knop na="Bewaard als onbewezen" disabled={h.trim().length < 10} doe={async () => { await stuur('brein/hypothese', { tekst: h }); zetH(''); await ververs() }}>Bewaren</Knop></div></Vlak>
      <Vlak titel="Getrainde modellen" className="xl:col-span-2"><Tabel leeg="Nog geen model getraind." kop={['Model', 'Keer getraind', 'Voorbeelden', 'Goed op onbekende koersen', 'Vingerafdruk']} rijen={d.modellen.map((m: Alles) => [m.naam, m.trainingen, getal(m.voorbeelden, 0), getal(m.goed_buiten_training, 1) + '%', <code>{m.vingerafdruk}</code>])} /><p className="text-zacht text-sm mt-2">50% is toeval.</p></Vlak>
      <Vlak titel="Tegenspraak tussen bronnen" className="xl:col-span-2">{d.conflicten.length ? <ul className="grid gap-2">{d.conflicten.map((c: Alles, i: number) => <li key={i}>{c.uitleg} <span className="text-zacht text-[13px]">{tijd(c.t)}</span></li>)}</ul> : <Leeg>Geen tegengestelde koppen gevonden in de laatste dagen.</Leeg>}</Vlak>
      <Vlak titel="Laatst toegevoegd" className="xl:col-span-2"><Tabel leeg="Het brein is nog leeg." kop={['Titel', 'Soort', 'Bron', 'Datum', 'Controle']} rijen={d.recent.map((x: Alles) => [x.titel, soort(x), x.bron, <span className="whitespace-nowrap">{x.gepubliceerd ?? 'onbekend'}</span>, <Merk soort={STAND[x.stand] ?? 'rust'}>{x.stand}</Merk>])} /></Vlak>
    </div>
  )
}

export function Opleidingen({ s }: { s: Alles }) {
  const { data, fout, ververs } = useData('medewerkers', 10000)
  const m = s.taalmodel.model
  return (
    <div className="grid gap-4">
      <Fout tekst={fout} />
      <Vlak titel="Hoe het werkt"><p className="max-w-[80ch]">De toets meet hoe goed het lokale taalmodel vragen beantwoordt in de rol van een medewerker. De vragen krijgen steeds nieuwe getallen en het antwoord is na te rekenen. Een niveau stijgt pas na twee goede antwoorden zonder hulp, en niveau 4 en 5 pas bij een herhaling een dag later. De regels komen van socratic-tutor (Jane Street). Het model wordt hier niet door getraind.</p>{!m && <p className="text-let mt-3">Toetsen kan nog niet: {s.taalmodel.reden}. Zie Systeeminstellingen.</p>}</Vlak>
      <div className="grid gap-4 lg:grid-cols-2">{(data ?? []).map((x: Alles) => <Vlak key={x.id} titel={x.naam} rechts={<Knop disabled={!m} doe={async () => { const r = await stuur('toets/' + x.id); if (!r.gedaan) throw new Error(r.reden); await ververs() }}>Toets afnemen</Knop>}><Niveaus n={x.niveaus} /></Vlak>)}</div>
    </div>
  )
}

export function Kalender() {
  const { data: d, fout } = useData('kalender', 60000)
  const [alles, zet] = useState(false)
  if (!d) return <Fout tekst={fout} />
  const nu = Date.now() / 1000, r = d.rentes
  return (
    <div className="grid gap-4">
      {d.fout && <p className="text-let">De kalender kon niet worden bijgewerkt. {d.t ? `Dit is de versie van ${tijd(d.t)}.` : 'Er is nog geen kalender.'} Zonder verse kalender worden er geen trades geopend.</p>}
      <Vlak titel="Deze week" rechts={<label className="flex items-center gap-2"><input type="checkbox" checked={alles} onChange={e => zet(e.target.checked)} />Ook minder belangrijk</label>}>
        <Tabel leeg={d.berichten.length ? 'Geen belangrijke berichten meer deze week.' : 'GEEN DATA'} kop={['Tijd', 'Valuta', 'Bericht', 'Belang', 'Verwacht', 'Vorige']} rijen={d.berichten.filter((b: Alles) => alles || b.belang === 3).map((b: Alles) => [<span className={`whitespace-nowrap ${b.t < nu ? 'text-zacht' : ''}`}>{tijd(b.t)}</span>, b.valuta, b.titel, <Merk soort={b.belang === 3 ? 'fout' : b.belang === 2 ? 'let' : 'rust'}>{['Vrije dag', 'Laag', 'Midden', 'Hoog'][b.belang]}</Merk>, b.verwacht || '–', b.vorige || '–'])} />
        <p className="text-zacht text-sm mt-2">Bron: Forex Factory. Tijden zijn de tijd van jouw computer.</p>
      </Vlak>
      <Vlak titel="Amerikaanse rentes">{r.length ? <><div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-4">{([['2j', '2 jaar'], ['10j', '10 jaar'], ['30j', '30 jaar']] as const).map(([k, n]) => <Cijfer key={k} naam={n} waarde={getal(r.at(-1)[k]) + '%'} uitleg={r.length > 5 ? `${plus(r.at(-1)[k] - r.at(-6)[k])} in vijf dagen` : ''} />)}<Cijfer naam="10 jaar min 2 jaar" waarde={plus(r.at(-1)['10j'] - r.at(-1)['2j'])} uitleg={r.at(-1).datum} /></div><Lijn naam="10-jaarsrente, verschil met begin van het jaar" eenheid=" punt" punten={r.map((x: Alles) => ({ x: x.datum, y: x['10j'] - r[0]['10j'] }))} /><p className="text-zacht text-sm mt-2">Bron: US Treasury.</p></> : <Leeg>GEEN DATA</Leeg>}</Vlak>
    </div>
  )
}

export function Nieuws() {
  const { data: d, fout } = useData('nieuws', 60000)
  const [b, zet] = useState('')
  if (!d) return <Fout tekst={fout} />
  return (
    <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_320px]">
      <Vlak titel="Koppen" rechts={<select className="!w-auto" aria-label="Bron" value={b} onChange={e => zet(e.target.value)}><option value="">Alle bronnen</option>{Object.keys(d.bronnen).map(x => <option key={x}>{x}</option>)}</select>}>{d.berichten.length ? <Koppen b={d.berichten.filter((x: Alles) => !b || x.bron === b)} /> : <Leeg>GEEN DATA. {d.fout}</Leeg>}</Vlak>
      <div className="grid gap-4 content-start">
        <Vlak titel="Bronnen"><ul className="grid gap-2">{Object.entries(d.bronnen as Record<string, Alles>).map(([k, x]) => <li key={k} className="flex justify-between gap-2"><span>{k}</span><Merk soort={x.goed ? 'goed' : 'fout'}>{x.goed ? `${x.berichten} berichten` : 'NIET BEREIKBAAR'}</Merk></li>)}</ul><p className="text-zacht text-sm mt-3">Opgehaald {tijd(d.t)}. Tekst van internet is alleen informatie en wordt nooit uitgevoerd.</p></Vlak>
        <Vlak titel="Fear & Greed, crypto">{d.angst?.[0] ? <Cijfer naam={tijd(d.angst[0].t, false)} waarde={`${d.angst[0].waarde} van 100`} uitleg={`${d.angst[0].naam}. Bron: alternative.me`} /> : <Leeg>GEEN DATA</Leeg>}</Vlak>
      </div>
    </div>
  )
}
