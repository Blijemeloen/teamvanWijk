import { type ReactNode, useState } from 'react'

export type Kleur = 'goed' | 'fout' | 'let' | 'rust' | 'goud'
const kleur: Record<Kleur, string> = { goed: 'text-op border-op/40', fout: 'text-neer border-neer/40', let: 'text-let border-let/40', rust: 'text-zacht border-lijn', goud: 'text-goud border-goud/40' }

export const Merk = ({ soort = 'rust', children }: { soort?: Kleur; children: ReactNode }) => (
  <span className={`inline-block rounded border px-2 py-0.5 text-[13px] font-medium whitespace-nowrap ${kleur[soort]}`}>{children}</span>
)

export const Vlak = ({ titel, rechts, children, className = '' }: { titel?: string; rechts?: ReactNode; children: ReactNode; className?: string }) => (
  <section className={`bg-vlak border border-lijn rounded-lg p-4 min-w-0 ${className}`}>
    {(titel || rechts) && <div className="flex flex-wrap items-center justify-between gap-2 mb-3">{titel && <h2 className="font-semibold text-base">{titel}</h2>}{rechts}</div>}
    {children}
  </section>
)

export const Cijfer = ({ naam, waarde, uitleg, kant }: { naam: string; waarde: ReactNode; uitleg?: ReactNode; kant?: number }) => (
  <div className="min-w-0">
    <div className="text-zacht text-[13px]">{naam}</div>
    <div className={`text-xl font-semibold ${kant ? (kant > 0 ? 'text-op' : 'text-neer') : ''}`}>{waarde}</div>
    {uitleg && <div className="text-zacht text-[13px]">{uitleg}</div>}
  </div>
)

export const Leeg = ({ children }: { children: ReactNode }) => <p className="text-zacht py-2">{children}</p>
export const Fout = ({ tekst }: { tekst: string }) => (tekst ? <p role="alert" className="text-neer border border-neer/40 rounded-md px-3 py-2 mb-3">{tekst}</p> : null)

export function Knop({ doe, children, soort = 'gewoon', bevestig, disabled, na }: { doe: () => Promise<unknown> | void; children: ReactNode; soort?: 'gewoon' | 'goud' | 'gevaar'; bevestig?: string; disabled?: boolean; na?: string }) {
  const [bezig, zet] = useState(false)
  const [t, zetT] = useState<{ goed: boolean; tekst: string } | null>(null)
  const stijl = { gewoon: 'border-lijn bg-vlak2 hover:border-zacht', goud: 'border-goud bg-goud text-nacht hover:brightness-110', gevaar: 'border-neer bg-neer text-nacht hover:brightness-110' }[soort]
  return (
    <span className="inline-flex flex-wrap items-center gap-2">
      <button type="button" disabled={bezig || disabled} className={`rounded-md border px-3.5 py-2 min-h-10 font-medium ${stijl}`} onClick={async () => {
        if (bevestig && !confirm(bevestig)) return
        zet(true); zetT(null)
        try { await doe(); if (na) zetT({ goed: true, tekst: na }) } catch (e) { zetT({ goed: false, tekst: (e as Error).message }) }
        zet(false)
      }}>{bezig ? 'Bezig…' : children}</button>
      {t && <span role="status" className={t.goed ? 'text-op text-sm' : 'text-neer text-sm'}>{t.tekst}</span>}
    </span>
  )
}

export const Tabel = ({ kop, rijen, leeg }: { kop: ReactNode[]; rijen: ReactNode[][]; leeg: string }) =>
  rijen.length ? (
    <div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr>{kop.map((k, i) => <th key={i}>{k}</th>)}</tr></thead><tbody>{rijen.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j}>{c}</td>)}</tr>)}</tbody></table></div>
  ) : <Leeg>{leeg}</Leeg>

export const Besluit = ({ b }: { b: string }) => <Merk soort={b === 'BUY' ? 'goed' : b === 'SELL' ? 'fout' : 'rust'}>{b}</Merk>
export const Oordeel = ({ o }: { o: string }) => <Merk soort={o === 'GOEDGEKEURD' ? 'goed' : o === 'KANDIDAAT' ? 'goud' : 'rust'}>{o}</Merk>
export const Kant = ({ n }: { n: number }) => <span className={n > 0 ? 'text-op' : n < 0 ? 'text-neer' : 'text-zacht'}>{n > 0 ? '▲ koop' : n < 0 ? '▼ verkoop' : 'geen'}</span>

/** Eén lijn, met waarden bij aanwijzen. */
export function Lijn({ punten, eenheid = '', hoogte = 160, naam }: { punten: { x: string; y: number }[]; eenheid?: string; hoogte?: number; naam: string }) {
  const [i, zet] = useState<number | null>(null)
  if (punten.length < 2) return <Leeg>Nog te weinig metingen voor een grafiek.</Leeg>
  const y = punten.map(p => p.y), lo = Math.min(...y, 0), hi = Math.max(...y, 0), W = 1000
  const X = (k: number) => (k / (punten.length - 1)) * W, Y = (v: number) => hoogte - 8 - ((v - lo) / (hi - lo || 1)) * (hoogte - 16)
  const p = punten[i ?? punten.length - 1]
  return (
    <figure>
      <figcaption className="flex justify-between text-sm text-zacht mb-1"><span>{naam}</span><span className="text-tekst">{p.x}: {p.y.toLocaleString('nl-NL', { maximumFractionDigits: 2 })}{eenheid}</span></figcaption>
      <svg viewBox={`0 0 ${W} ${hoogte}`} preserveAspectRatio="none" className="w-full" style={{ height: hoogte }} role="img" aria-label={`${naam}, nu ${y.at(-1)}${eenheid}`} onPointerLeave={() => zet(null)}
        onPointerMove={e => { const r = e.currentTarget.getBoundingClientRect(); zet(Math.max(0, Math.min(punten.length - 1, Math.round(((e.clientX - r.left) / r.width) * (punten.length - 1))))) }}>
        <line x1={0} x2={W} y1={Y(0)} y2={Y(0)} stroke="var(--color-lijn)" vectorEffect="non-scaling-stroke" />
        <polyline fill="none" stroke="var(--color-goud)" strokeWidth={2} vectorEffect="non-scaling-stroke" points={punten.map((q, k) => `${X(k)},${Y(q.y)}`).join(' ')} />
        {i !== null && <line x1={X(i)} x2={X(i)} y1={0} y2={hoogte} stroke="var(--color-zacht)" vectorEffect="non-scaling-stroke" />}
      </svg>
    </figure>
  )
}

export const Balk = ({ deel, grens, naam, tekst }: { deel: number; grens: number; naam: string; tekst: string }) => {
  const f = Math.min(1, Math.max(0, deel / grens))
  return (
    <div>
      <div className="flex justify-between text-sm mb-1"><span>{naam}</span><span className="text-zacht">{tekst}</span></div>
      <div className="h-2 rounded bg-vlak2 overflow-hidden" role="meter" aria-label={naam} aria-valuenow={Math.round(f * 100)} aria-valuemin={0} aria-valuemax={100}><div className={`h-full ${f > .8 ? 'bg-neer' : f > .5 ? 'bg-let' : 'bg-op'}`} style={{ width: `${f * 100}%` }} /></div>
    </div>
  )
}
