import { useCallback, useEffect, useRef, useState } from 'react'

/* eslint-disable @typescript-eslint/no-explicit-any */
export type Alles = any

export async function haal(pad: string): Promise<Alles> {
  const r = await fetch('/api/' + pad)
  if (!r.ok) throw new Error((await r.json().catch(() => null))?.detail ?? 'Fout ' + r.status)
  return r.json()
}

export async function stuur(pad: string, body: unknown = {}): Promise<Alles> {
  const r = await fetch('/api/' + pad, { method: 'POST', headers: { 'content-type': 'application/json', 'x-tvw': '1' }, body: JSON.stringify(body) })
  const j = await r.json().catch(() => null)
  if (!r.ok) throw new Error(typeof j?.detail === 'string' ? j.detail : 'Ongeldige invoer')
  return j
}

/** Haalt gegevens op en ververst ze. Bij een fout blijft de fout zichtbaar; oude cijfers worden dan niet als nieuw getoond. */
export function useData(pad: string | null, elke = 10000) {
  const [data, zet] = useState<Alles>(null)
  const [fout, zetFout] = useState('')
  const nu = useRef(pad)
  nu.current = pad
  const ververs = useCallback(async () => {
    if (!pad) return
    try {
      const d = await haal(pad)
      if (nu.current === pad) { zet(d); zetFout('') }
    } catch (e) {
      if (nu.current === pad) zetFout(e instanceof TypeError ? 'Geen verbinding met het programma' : (e as Error).message)
    }
  }, [pad])
  useEffect(() => {
    zet(null); zetFout('')
    ververs()
    if (!elke) return
    const i = setInterval(() => document.hidden || ververs(), elke)
    return () => clearInterval(i)
  }, [ververs, elke])
  return { data, fout, ververs }
}

type Luister = (soort: string, data: Alles) => void
const luisteraars = new Set<Luister>()
export let live = false
let begonnen = false

function verbind(wacht = 1000) {
  const s = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws')
  let klop = Date.now()
  const zet = (v: boolean) => { live = v; luisteraars.forEach(f => f('live', v)) }
  const i = setInterval(() => { if (Date.now() - klop > 15000) s.close() }, 5000)
  s.onopen = () => { wacht = 1000; zet(true) }
  s.onmessage = e => { klop = Date.now(); const m = JSON.parse(e.data); luisteraars.forEach(f => f(m.soort, m.data)) }
  s.onclose = () => { clearInterval(i); zet(false); setTimeout(() => verbind(Math.min(wacht * 2, 15000)), wacht) }
}

export function useLive(f: Luister) {
  const r = useRef(f)
  r.current = f
  useEffect(() => {
    const l: Luister = (s, d) => r.current(s, d)
    luisteraars.add(l)
    if (!begonnen) { begonnen = true; verbind() }
    return () => { luisteraars.delete(l) }
  }, [])
}

const nl = (n: number, d: number) => (Math.abs(n) < .5 * 10 ** -d ? 0 : n).toLocaleString('nl-NL', { minimumFractionDigits: d, maximumFractionDigits: d })
export const getal = (n: Alles, d = 2) => (typeof n === 'number' && isFinite(n) ? nl(n, d) : '–')
export const plus = (n: Alles, d = 2) => (typeof n === 'number' && isFinite(n) ? (n >= .5 * 10 ** -d ? '+' : '') + nl(n, d) : '–')
export const prijs = (n: Alles) => (typeof n === 'number' && isFinite(n) ? nl(n, Math.abs(n) < 5 ? 5 : Math.abs(n) < 500 ? 3 : 2) : '–')
export const tijd = (t: Alles, uur = true) => (t ? new Date(t * 1000).toLocaleString('nl-NL', uur ? { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' } : { day: 'numeric', month: 'short', year: 'numeric' }) : '–')
/** Servertijd van MetaTrader is geen echte UTC-tijd; toon hem zoals hij in MT5 staat. */
export const servertijd = (t: Alles) => (t ? new Date(t * 1000).toLocaleString('nl-NL', { timeZone: 'UTC', day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : '–')

const DEEL: Record<string, string> = { trend_ema: 'EMA-kruising', donchian: 'Uitbraak', rsi_terug: 'RSI terug', bollinger_terug: 'Bollinger terug', londen: 'Londen-uitbraak', newyork: 'New York-uitbraak', macd_momentum: 'MACD-momentum', price_action: 'Price action', smc_sweep: 'SMC-sweep', smc_orderblock: 'SMC-orderblock', fibonacci: 'Fibonacci', zscore: 'Z-score', scalp_vwap: 'VWAP-scalp', swing: 'Swing', combinatie: 'Uitbraak met trend en ADX', ml_gbm: 'Machine learning', trend_d1: 'met de dagtrend mee', tegen_d1: 'tegen de dagtrend in', londen_ny: 'alleen overdag', beweeglijk: 'beweeglijke markt', rustig: 'rustige markt' }
/** Leesbare naam van een strategie met zijn filter. */
export const strat = (n: string | null) => (n ?? '–').split(/ ?\+ ?/).map(x => DEEL[x] ?? x).join(', ')
