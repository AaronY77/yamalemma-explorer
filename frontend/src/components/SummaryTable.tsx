import type { SummaryGroup } from '../api'
import { RateBar } from './RateBar'

type Props = { groups: SummaryGroup[]; onSelect: (role: string, operator: string | null) => void }

export function SummaryTable({ groups, onSelect }: Props) {
  return (
    <table className="summary">
      <thead>
        <tr>
          <th>Items</th>
          <th>Reader suspicion</th>
          <th>Lean-checked evidence</th>
        </tr>
      </thead>
      <tbody>
        {groups.map((g) => (
          <tr
            key={`${g.role}-${g.operator ?? 'all'}`}
            className={g.operator ? 'sub' : 'total'}
            onClick={() => onSelect(g.role, g.operator)}
          >
            <td>{g.operator ? g.operator.replace('_', ' ') : `All ${g.role}s`}</td>
            <td>
              <RateBar rate={g.reader} />
            </td>
            <td>
              <RateBar rate={g.evidence_checked} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
