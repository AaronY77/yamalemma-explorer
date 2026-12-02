import type { AuditDetail } from '../api'

export function AuditDetailView({ audit }: { audit: AuditDetail }) {
  const { item } = audit
  return (
    <section className="detail">
      <h3>{item.problem ?? item.id}</h3>
      <p className="muted">
        {item.role ?? 'unlabeled'}
        {item.operator && ` · ${item.operator}`}
        {item.mutation_detail && ` · ${item.mutation_detail}`}
        {item.equivalence_bucket && ` · equivalence: ${item.equivalence_bucket}`}
      </p>
      {item.informal && (
        <>
          <h4>Informal statement</h4>
          <p className="informal">{item.informal}</p>
        </>
      )}
      {item.signature && (
        <>
          <h4>Lean signature</h4>
          <pre>{item.signature}</pre>
        </>
      )}
      <h4>Claims ({audit.claims.length})</h4>
      {audit.claims.length === 0 && <p className="muted">The reader raised no claim on this item.</p>}
      {audit.claims.map((c) => (
        <div key={c.claim_id} className={`claim ${c.verdict === 'EVIDENCE-CHECKED' ? 'checked' : ''}`}>
          <strong>{c.verdict ?? 'no verdict'}</strong> · {c.type} via {c.probe_kind}
          {c.edit_from !== null && (
            <pre>
              {c.edit_from} ⟶ {c.edit_to}
            </pre>
          )}
          {c.explanation && <p>{c.explanation}</p>}
        </div>
      ))}
      <h4>Model calls ({audit.calls.length})</h4>
      <table className="calls">
        <thead>
          <tr>
            <th>Stage</th>
            <th>Model</th>
            <th>Tokens in/out</th>
            <th>Seconds</th>
            <th>Cost</th>
          </tr>
        </thead>
        <tbody>
          {audit.calls.map((m, i) => (
            <tr key={i}>
              <td>{m.stage ?? m.role}</td>
              <td>{m.model}</td>
              <td>
                {m.input_tokens ?? '—'}/{m.output_tokens ?? '—'}
              </td>
              <td>{m.elapsed_seconds?.toFixed(1) ?? '—'}</td>
              <td>{m.cost_usd === null ? '—' : `$${m.cost_usd.toFixed(4)}`}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
