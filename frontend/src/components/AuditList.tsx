import type { AuditRow } from '../api'

type Props = { rows: AuditRow[]; selected: number | null; onSelect: (id: number) => void }

export function AuditList({ rows, selected, onSelect }: Props) {
  if (rows.length === 0) return <p className="muted">No audits match these filters.</p>
  return (
    <table className="audits">
      <thead>
        <tr>
          <th>Problem</th>
          <th>Role</th>
          <th>Defect type</th>
          <th>Reader claims</th>
          <th>Lean-checked</th>
          <th>Cost</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={r.id} className={r.id === selected ? 'selected' : ''} onClick={() => onSelect(r.id)}>
            <td>{r.problem ?? r.item_id}</td>
            <td>{r.role ?? '—'}</td>
            <td>{r.operator ?? '—'}</td>
            <td>{r.reader_claims}</td>
            <td>{r.evidence_checked ? 'yes' : 'no'}</td>
            <td>{r.cost_usd === null ? '—' : `$${r.cost_usd.toFixed(3)}`}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
