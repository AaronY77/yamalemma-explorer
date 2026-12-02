import type { Rate } from '../api'

export function formatRate(r: Rate): string {
  if (!r.n || r.rate === null) return '—'
  const pct = Math.round(r.rate * 100)
  if (!r.wilson95) return `${r.hits}/${r.n} (${pct}%)`
  const [lo, hi] = r.wilson95.map((x) => Math.round(x * 100))
  return `${r.hits}/${r.n} (${pct}%, 95% CI ${lo}–${hi}%)`
}

export function RateBar({ rate }: { rate: Rate }) {
  const ci = rate.wilson95
  return (
    <div className="rate">
      <svg viewBox="0 0 100 8" className="bar" role="img" aria-label={formatRate(rate)}>
        <rect x="0" y="3" width="100" height="2" className="track" />
        {ci && <rect x={ci[0] * 100} y="1" width={(ci[1] - ci[0]) * 100} height="6" className="ci" />}
        {rate.rate !== null && <rect x={rate.rate * 100 - 0.75} y="0" width="1.5" height="8" className="point" />}
      </svg>
      <span>{formatRate(rate)}</span>
    </div>
  )
}
