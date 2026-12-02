export type Rate = { hits: number; n: number; rate: number | null; wilson95: [number, number] | null }

export type Run = { id: number; name: string; prompt_version: string | null; audits: number; cost_usd: number }

export type SummaryGroup = { role: string; operator: string | null; reader: Rate; evidence_checked: Rate }

export type AuditRow = {
  id: number
  item_id: string
  problem: string | null
  role: string | null
  operator: string | null
  reader_claims: number
  evidence_checked: boolean
  cost_usd: number | null
}

export type Claim = {
  claim_id: string
  type: string | null
  probe_kind: string | null
  location: string | null
  edit_from: string | null
  edit_to: string | null
  explanation: string | null
  verdict: string | null
}

export type ModelCall = {
  role: string | null
  stage: string | null
  model: string | null
  status: string | null
  input_tokens: number | null
  output_tokens: number | null
  cost_usd: number | null
  elapsed_seconds: number | null
}

export type AuditDetail = {
  id: number
  run: string
  item: {
    id: string
    problem: string | null
    role: string | null
    operator: string | null
    mutation_detail: string | null
    equivalence_bucket: string | null
    informal: string | null
    signature: string | null
  }
  status: string | null
  finding_status: string | null
  evidence_checked: boolean
  cost_usd: number | null
  elapsed_seconds: number | null
  claims: Claim[]
  calls: ModelCall[]
}

const BASE = import.meta.env.VITE_API_BASE ?? ''

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`)
  if (!res.ok) throw new Error(`${res.status} ${res.statusText} for ${path}`)
  return res.json() as Promise<T>
}

export const api = {
  runs: () => get<Run[]>('/api/runs'),
  summary: (runId: number) => get<{ run: string; groups: SummaryGroup[] }>(`/api/runs/${runId}/summary`),
  audits: (runId: number, params: Record<string, string>) =>
    get<AuditRow[]>(`/api/runs/${runId}/audits?${new URLSearchParams(params)}`),
  audit: (id: number) => get<AuditDetail>(`/api/audits/${id}`),
}
