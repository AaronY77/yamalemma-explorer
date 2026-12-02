import { useEffect, useState } from 'react'
import { api, type AuditDetail, type AuditRow, type Run, type SummaryGroup } from './api'
import { AuditDetailView } from './components/AuditDetailView'
import { AuditList } from './components/AuditList'
import { SummaryTable } from './components/SummaryTable'

type Filters = { role: string; operator: string; checked: string }

const EMPTY: Filters = { role: '', operator: '', checked: '' }

export default function App() {
  const [runs, setRuns] = useState<Run[]>([])
  const [runId, setRunId] = useState<number | null>(null)
  const [groups, setGroups] = useState<SummaryGroup[]>([])
  const [filters, setFilters] = useState<Filters>(EMPTY)
  const [rows, setRows] = useState<AuditRow[]>([])
  const [selected, setSelected] = useState<number | null>(null)
  const [detail, setDetail] = useState<AuditDetail | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    api
      .runs()
      .then((rs) => {
        setRuns(rs)
        const largest = [...rs].sort((a, b) => b.audits - a.audits)[0]
        if (largest) setRunId(largest.id)
      })
      .catch((e: Error) => setError(e.message))
  }, [])

  useEffect(() => {
    if (runId === null) return
    setSelected(null)
    setDetail(null)
    api.summary(runId).then((s) => setGroups(s.groups)).catch((e: Error) => setError(e.message))
  }, [runId])

  useEffect(() => {
    if (runId === null) return
    const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => v !== ''))
    api.audits(runId, params).then(setRows).catch((e: Error) => setError(e.message))
  }, [runId, filters])

  useEffect(() => {
    if (selected === null) return
    api.audit(selected).then(setDetail).catch((e: Error) => setError(e.message))
  }, [selected])

  const operators = [...new Set(groups.map((g) => g.operator).filter((o): o is string => o !== null))]

  return (
    <main>
      <header>
        <h1>Yamalemma Explorer</h1>
        <p className="muted">Audit runs over PutnamBench Lean 4 statements: what the LLM reader suspected and what the Lean kernel confirmed.</p>
      </header>
      {error && <p className="error">{error}</p>}
      <label>
        Run{' '}
        <select value={runId ?? ''} onChange={(e) => setRunId(Number(e.target.value))}>
          {runs.map((r) => (
            <option key={r.id} value={r.id}>
              {r.name} · {r.audits} audits · ${r.cost_usd.toFixed(2)}
            </option>
          ))}
        </select>
      </label>
      <SummaryTable
        groups={groups}
        onSelect={(role, operator) => setFilters({ ...filters, role, operator: operator ?? '' })}
      />
      <div className="filters">
        <select value={filters.role} onChange={(e) => setFilters({ ...filters, role: e.target.value })}>
          <option value="">All roles</option>
          <option value="mutant">Mutants</option>
          <option value="original">Originals</option>
        </select>
        <select value={filters.operator} onChange={(e) => setFilters({ ...filters, operator: e.target.value })}>
          <option value="">All defect types</option>
          {operators.map((o) => (
            <option key={o} value={o}>
              {o}
            </option>
          ))}
        </select>
        <select value={filters.checked} onChange={(e) => setFilters({ ...filters, checked: e.target.value })}>
          <option value="">Any evidence</option>
          <option value="true">Lean-checked</option>
          <option value="false">Not checked</option>
        </select>
        <button onClick={() => setFilters(EMPTY)}>Clear</button>
      </div>
      <div className="split">
        <AuditList rows={rows} selected={selected} onSelect={setSelected} />
        {detail && <AuditDetailView audit={detail} />}
      </div>
    </main>
  )
}
