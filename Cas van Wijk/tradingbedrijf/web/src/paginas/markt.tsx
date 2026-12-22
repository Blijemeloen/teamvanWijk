import { useEffect, useRef, useState } from 'react'
import { CandlestickSeries, createChart, HistogramSeries, type IChartApi, LineSeries, LineStyle } from 'lightweight-charts'
import { type Alles, getal, haal, plus, prijs, strat, servertijd, stuur, tijd, useData, useLive } from '../api'
import { Besluit, Cijfer, Fout, Knop, Leeg, Merk, Tabel, Vlak } from '../ui'
import { KoersStand } from './kantoor'

export const NAMEN = ['XAUUSD', 'EURUSD', 'GBPUSD', 'USDJPY', 'NAS100', 'US30', 'SP500', 'BTCUSD', 'ETHUSD']
const TF = ['M1', 'M5', 'M15', 'M30', 'H1', 'H4', 'D1', 'W1']
const KiesMarkt = ({ m, zet }: { m: string; zet: (m: string) => void }) => <label className="flex items-center gap-2"><span className="text-zacht">Markt</span><select className="!w-auto" value={m} onChange={e => zet(e.target.value)}>{NAMEN.map(n => <option key={n}>{n}</option>)}</select></label>
const richting = (n: number) => (n > 0 ? <span className="text-op">▲ omhoog</span> : n < 0 ? <span className="text-neer">▼ omlaag</span> : 'zijwaarts')

export function Markten({ s }: { s: Alles }) {
  const { data, fout } = useData('markten', 5000)
  const { data: c } = useData('correlaties', 120000)
  const [k, zet] = useState<Record<string, Alles>>({})
  useLive((soort, d) => { if (soort === 'koersen') zet(d) })
  const n = c ? Object.keys(c) : []
  return (
    <div className="grid gap-4">
      <Fout tekst={fout} />
      <Vlak titel="Koersen van je broker">
        <Tabel leeg="Laden…" kop={['Markt', 'Naam bij broker', 'Bied', 'Laat', 'Spread', 'Stand', 'Lokale historie tot']} rijen={(data ?? []).map((x: Alles) => { const q = k[x.markt] ?? x.koers; return [<b>{x.markt}</b>, x.symbool ?? '–', q ? prijs(q.bied) : '–', q ? prijs(q.laat) : '–', q ? prijs(q.spread) : '–', <KoersStand x={{ ...x, koers: q }} verbonden={s.mt5.verbonden} />, x.historie_tot ? <span className="whitespace-nowrap">{servertijd(x.historie_tot)} <span className="text-zacht">{x.historie_bron || 'MT5'}</span></span> : 'GEEN DATA'] })} />
      </Vlak>
      <Vlak titel="Samenhang tussen markten">
        <p className="text-zacht text-sm mb-3">Dagrendementen van de laatste 60 dagen. 1 betekent altijd samen, 0 geen verband, −1 altijd tegengesteld.</p>
        {n.length > 1 ? <Tabel leeg="" kop={['', ...n]} rijen={n.map(a => [<b>{a}</b>, ...n.map(b => { const v = c[a][b]; return <span className={a === b ? 'text-zacht' : v === null ? 'text-zacht' : Math.abs(v) > .7 ? 'text-goud font-semibold' : ''}>{v === null ? '–' : getal(v)}</span> })])} /> : <Leeg>GEEN DATA</Leeg>}
      </Vlak>
    </div>
  )
}

const LIJNEN: [string, string, string][] = [['ema20', 'EMA20', '#d9b25f'], ['ema50', 'EMA50', '#6ea8ff'], ['ema200', 'EMA200', '#c58bf0'], ['vwap', 'VWAP', '#e8ecf3'], ['bb_hoog', 'Bollinger', '#7f8da6']]

export function Grafieken() {
  const [m, zetM] = useState('XAUUSD'), [tf, zetTf] = useState('H1')
  const [aan, zetAan] = useState<string[]>(['ema50', 'ema200'])
  const { data: d, fout } = useData(`kaarsen?markt=${m}&tf=${tf}&n=400`, 15000)
  const vak = useRef<HTMLDivElement>(null), grafiek = useRef<IChartApi>(null), beeld = useRef(''), bereik = useRef<Alles>(null)
  useEffect(() => {
    if (!vak.current || !d?.kaarsen?.length) return
    const g = createChart(vak.current, { autoSize: true, layout: { background: { color: 'transparent' }, textColor: '#9aa7bd', fontFamily: 'Archivo Variable' }, grid: { vertLines: { color: '#1a2435' }, horzLines: { color: '#1a2435' } }, timeScale: { timeVisible: true, borderColor: '#26334a' }, rightPriceScale: { borderColor: '#26334a' }, localization: { locale: 'nl-NL' } })
    grafiek.current = g
    const dec = m.includes('JPY') ? 3 : m.length === 6 && !/XAU|BTC|ETH|NAS/.test(m) ? 5 : 2
    const k = g.addSeries(CandlestickSeries, { upColor: '#3fbf83', downColor: '#ef6b6b', borderVisible: false, wickUpColor: '#3fbf83', wickDownColor: '#ef6b6b', priceFormat: { type: 'price', precision: dec, minMove: 10 ** -dec } })
    k.setData(d.kaarsen.map((x: number[]) => ({ time: x[0] as Alles, open: x[1], high: x[2], low: x[3], close: x[4] })))
    const v = g.addSeries(HistogramSeries, { priceScaleId: 'vol', priceFormat: { type: 'volume' }, color: '#26334a', lastValueVisible: false, priceLineVisible: false })
    v.priceScale().applyOptions({ scaleMargins: { top: .88, bottom: 0 } })
    v.setData(d.kaarsen.map((x: number[]) => ({ time: x[0] as Alles, value: x[5] })))
    for (const [id, , kleur] of LIJNEN) if (aan.includes(id)) for (const q of id === 'bb_hoog' ? ['bb_hoog', 'bb_laag'] : [id]) {
      g.addSeries(LineSeries, { color: kleur, lineWidth: 2, lastValueVisible: false, priceLineVisible: false, crosshairMarkerVisible: false }).setData(d.lijnen[q].map((y: number | null, i: number) => (y === null ? { time: d.kaarsen[i][0] } : { time: d.kaarsen[i][0], value: y })))
    }
    if (aan.includes('zones') && d.analyse) {
      for (const n of [...d.analyse.steun, ...d.analyse.weerstand]) k.createPriceLine({ price: n.prijs, color: '#9aa7bd', lineWidth: 1, lineStyle: LineStyle.Dashed, axisLabelVisible: true, title: `${n.keer}x` })
      for (const o of d.analyse.orderblocks) k.createPriceLine({ price: o.kant > 0 ? o.tot : o.van, color: o.kant > 0 ? '#3fbf83' : '#ef6b6b', lineWidth: 1, lineStyle: LineStyle.Dotted, axisLabelVisible: false, title: 'orderblock' })
    }
    if (beeld.current === m + tf && bereik.current) g.timeScale().setVisibleLogicalRange(bereik.current)
    else g.timeScale().setVisibleLogicalRange({ from: d.kaarsen.length - 160, to: d.kaarsen.length + 4 })
    beeld.current = m + tf
    return () => { bereik.current = g.timeScale().getVisibleLogicalRange(); g.remove() }
  }, [d, aan, m, tf])
  const a = d?.analyse
  return (
    <div className="grid gap-4">
      <div className="flex flex-wrap items-center gap-3">
        <KiesMarkt m={m} zet={zetM} />
        <div className="flex flex-wrap gap-1" role="group" aria-label="Tijdframe">{TF.map(t => <button key={t} type="button" aria-pressed={t === tf} onClick={() => zetTf(t)} className={`rounded-md px-3 min-h-10 border ${t === tf ? 'border-goud text-goud' : 'border-lijn hover:border-zacht'}`}>{t}</button>)}</div>
      </div>
      <div className="flex flex-wrap gap-x-5 gap-y-2" role="group" aria-label="Lijnen">{[...LIJNEN, ['zones', 'Steun, weerstand en orderblocks', '#9aa7bd']].map(([id, naam, kleur]) => <label key={id} className="flex items-center gap-2"><input type="checkbox" checked={aan.includes(id)} onChange={() => zetAan(x => (x.includes(id) ? x.filter(y => y !== id) : [...x, id]))} /><span className="w-3 h-0.5" style={{ background: kleur }} />{naam}</label>)}</div>
      <Fout tekst={fout} />
      <Vlak titel={`${m} ${tf}`} rechts={d && <Merk soort={d.bron === 'MetaTrader 5' ? 'goed' : d.bron === 'GEEN DATA' ? 'fout' : 'let'}>{d.bron}</Merk>}>
        {d && !d.kaarsen.length ? <Leeg>GEEN DATA. {m} {tf} komt binnen zodra MetaTrader 5 verbonden is.</Leeg> : <div ref={vak} className="h-[55vh] min-h-80" role="img" aria-label={`Kaarsgrafiek van ${m} ${tf}`} />}
        <p className="text-zacht text-[13px] mt-2">Tijd is servertijd van MetaTrader. Laatste gesloten kaars: {servertijd(d?.kaarsen?.at(-1)?.[0])}. Grafiek: <a className="underline" href="https://www.tradingview.com/" target="_blank" rel="noreferrer">TradingView Lightweight Charts</a>.</p>
      </Vlak>
      {a && <Vlak titel="Metingen op deze kaars"><div className="grid grid-cols-2 sm:grid-cols-4 xl:grid-cols-6 gap-4">
        <Cijfer naam="Trend (EMA50)" waarde={richting(a.trend)} /><Cijfer naam="Marktstructuur" waarde={richting(a.structuur)} /><Cijfer naam="RSI" waarde={getal(a.rsi, 1)} /><Cijfer naam="ADX" waarde={getal(a.adx, 1)} /><Cijfer naam="ATR" waarde={prijs(a.atr)} /><Cijfer naam="Tickvolume" waarde={getal(a.volume) + '×'} uitleg="tegen het gemiddelde" />
      </div></Vlak>}
    </div>
  )
}

export function Dossier({ d }: { d: Alles }) {
  return (
    <div className="grid gap-4">
      <Vlak titel={`${d.markt}, ${tijd(d.t)}`} rechts={<Besluit b={d.besluit} />}>
        <p className="mb-3 max-w-[80ch]">{d.reden}</p>
        {d.order && <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-3"><Cijfer naam="Strategie" waarde={<span className="text-base">{strat(d.order.strategie)}</span>} uitleg={d.order.oordeel} /><Cijfer naam="Instap" waarde={prijs(d.order.instap)} /><Cijfer naam="Stop-loss" waarde={prijs(d.order.stop)} /><Cijfer naam="Doel" waarde={prijs(d.order.doel)} /></div>}
        <Tabel leeg="" kop={['Stap', 'Onderdeel', 'Uitkomst', '']} rijen={d.stappen.map((x: Alles) => [x.nr, <span className="whitespace-nowrap">{x.naam}</span>, x.tekst, x.goed ? <span className="text-op whitespace-nowrap">✓ in orde</span> : <span className="text-let whitespace-nowrap">✗ niet</span>])} />
      </Vlak>
      {d.risico && <Vlak titel="Controles van het risicosysteem"><Tabel leeg="" kop={['Controle', 'Uitkomst', 'Uitleg']} rijen={d.risico.controles.map((c: Alles) => [c[0], c[1] ? <span className="text-op">✓ ja</span> : <span className="text-neer">✗ nee</span>, c[2]])} /></Vlak>}
    </div>
  )
}

export function Analyses({ s }: { s: Alles }) {
  const [m, zetM] = useState('XAUUSD'), [model, zetModel] = useState(false)
  const { data: lijst, ververs } = useData('voorstellen?markt=' + m, 10000)
  const [d, zetD] = useState<Alles>(null), [stap, zetStap] = useState('')
  useLive((soort, x) => { if (soort === 'stap' && x.markt === m) zetStap(`Stap ${x.nr}: ${x.naam}`) })
  const id = lijst?.[0]?.id
  useEffect(() => { zetD(null); if (id) haal('voorstellen/' + id).then(v => zetD(v.dossier)).catch(() => {}) }, [id, m])
  const T = d?.analyse
  return (
    <div className="grid gap-4">
      <div className="flex flex-wrap items-center gap-4">
        <KiesMarkt m={m} zet={zetM} />
        <Knop soort="goud" doe={async () => { zetStap('Begint…'); try { zetD(await stuur('analyse', { markt: m, met_model: model })); await ververs() } finally { zetStap('') } }}>Analyseer nu</Knop>
        <label className="flex items-center gap-2"><input type="checkbox" disabled={!s.taalmodel.model} checked={model} onChange={e => zetModel(e.target.checked)} />Laat het taalmodel het debat uitschrijven{!s.taalmodel.model && ' (Ollama ontbreekt)'}</label>
        <span role="status" className="text-goud">{stap}</span>
      </div>
      {!d ? <Leeg>{lijst && !lijst.length ? 'Nog geen analyse van deze markt.' : 'Laden…'}</Leeg> : <>
        {T && <Vlak titel="Alle tijdframes" rechts={<Merk soort={d.live ? 'goed' : 'let'}>{d.bron}</Merk>}><Tabel leeg="" kop={['', 'Trend', 'Structuur', 'RSI', 'MACD', 'ADX', 'Laatste signaal', 'Kwaliteit']} rijen={TF.map(t => { const x = T[t], q = d.kwaliteit[t]; return [<b>{t}</b>, ...(x ? [richting(x.trend), richting(x.structuur), getal(x.rsi, 1), plus(x.macd), getal(x.adx, 1), [x.sweep && 'sweep', x.choch && 'CHoCH', x.bos && 'BOS', x.fvg.length && `${x.fvg.length} FVG`, x.orderblocks.length && `${x.orderblocks.length} orderblocks`].filter(Boolean).join(', ') || '–'] : ['–', '–', '–', '–', '–', '–']), q?.goed ? <span className="text-op">goed</span> : <span className="text-let">{q?.reden ?? 'GEEN DATA'}</span>] })} /></Vlak>}
        <Dossier d={d} />
        {d.nieuws?.length > 0 && <Vlak titel="Koppen over deze markt"><Koppen b={d.nieuws} /></Vlak>}
      </>}
    </div>
  )
}

export const Koppen = ({ b }: { b: Alles[] }) => <ul className="grid gap-3">{b.map((x, i) => <li key={i}>{x.link ? <a className="underline decoration-lijn underline-offset-4 hover:decoration-goud" href={x.link} target="_blank" rel="noreferrer noopener">{x.titel}</a> : x.titel}<span className="block text-zacht text-[13px]">{x.bron}, {tijd(x.t)}</span></li>)}</ul>

export function Debat() {
  const [m, zetM] = useState('XAUUSD')
  const { data: lijst } = useData('voorstellen?markt=' + m, 15000)
  const [d, zetD] = useState<Alles>(null)
  const id = lijst?.[0]?.id
  useEffect(() => { zetD(null); if (id) haal('voorstellen/' + id).then(v => zetD(v.dossier)).catch(() => {}) }, [id, m])
  return (
    <div className="grid gap-4">
      <KiesMarkt m={m} zet={zetM} />
      <p className="text-zacht max-w-[75ch]">Het debat zet de feiten naast elkaar. Wie de meeste argumenten heeft, wint niet: een order kan alleen uit een geteste strategie komen, en de riskmanager kan altijd nee zeggen.</p>
      {!d?.debat ? <Leeg>{lijst && !lijst.length ? 'Nog geen debat over deze markt. Start een analyse bij Marktanalyses.' : 'Laden…'}</Leeg> : <div className="grid gap-4 lg:grid-cols-2">
        {([['bull', 'Bull: waarom kopen', 'text-op'], ['bear', 'Bear: waarom verkopen', 'text-neer']] as const).map(([k, naam, kleur]) => { const x = d.debat[k]; return (
          <Vlak key={k} titel={naam} rechts={<Merk>geschreven door {x.geschreven_door}</Merk>}>
            {x.tekst && <p className="mb-3">{x.tekst}</p>}
            {x.argumenten.length ? <ul className="grid gap-2 mb-4">{x.argumenten.map((a: Alles, i: number) => <li key={i}><span className={kleur}>{k === 'bull' ? '▲' : '▼'}</span> {a.tekst}<span className="block text-zacht text-[13px]">{a.zwak}</span></li>)}</ul> : <Leeg>Geen feiten aan deze kant.</Leeg>}
            <h3 className="font-medium mb-1">Kritiek op de ander</h3>
            {x.kritiek.length ? <ul className="grid gap-2 text-sm">{x.kritiek.map((a: string, i: number) => <li key={i}>{a}</li>)}</ul> : <Leeg>Niets te bekritiseren.</Leeg>}
          </Vlak>) })}
      </div>}
      {d && <p className="text-zacht text-sm">Uit de analyse van {tijd(d.t)}. Besluit: {d.besluit}.</p>}
    </div>
  )
}

export function Voorstellen() {
  const [alleen, zetAlleen] = useState(false)
  const { data, fout } = useData('voorstellen?alleen_handel=' + alleen, 10000)
  const [d, zetD] = useState<Alles>(null)
  return (
    <div className="grid gap-4">
      <Fout tekst={fout} />
      <label className="flex items-center gap-2"><input type="checkbox" checked={alleen} onChange={e => zetAlleen(e.target.checked)} />Alleen koop en verkoop</label>
      {d && <><Knop doe={() => zetD(null)}>Terug naar de lijst</Knop><Dossier d={d} /></>}
      {!d && <Vlak><Tabel leeg="Nog geen voorstellen." kop={['Tijd', 'Markt', 'Besluit', 'Reden', '']} rijen={(data ?? []).map((v: Alles) => [<span className="whitespace-nowrap">{tijd(v.t)}</span>, v.markt, <Besluit b={v.besluit} />, v.reden, <Knop doe={async () => { const x = (await haal('voorstellen/' + v.id)).dossier; if (!x.stappen) throw new Error('Opgeruimd: dossiers zonder trade blijven twee dagen'); zetD(x) }}>Dossier</Knop>])} /></Vlak>}
    </div>
  )
}
