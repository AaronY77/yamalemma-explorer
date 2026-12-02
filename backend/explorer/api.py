from collections import defaultdict
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from .db import engine, get_session
from .models import Audit, Base, Item, Run
from .stats import wilson

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Yamalemma Explorer", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=["*"])


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/runs")
def list_runs(session: Session = Depends(get_session)):
    rows = session.execute(
        select(Run, func.count(Audit.id), func.coalesce(func.sum(Audit.cost_usd), 0.0))
        .outerjoin(Audit)
        .group_by(Run.id)
        .order_by(Run.name)
    ).all()
    return [
        {"id": r.id, "name": r.name, "prompt_version": r.prompt_version, "audits": n, "cost_usd": round(cost, 4)}
        for r, n, cost in rows
    ]


def rate(hits, n):
    ci = wilson(hits, n)
    return {"hits": hits, "n": n, "rate": hits / n if n else None, "wilson95": ci}


@app.get("/api/runs/{run_id}/summary")
def run_summary(run_id: int, session: Session = Depends(get_session)):
    run = session.get(Run, run_id)
    if not run:
        raise HTTPException(404, "run not found")
    rows = session.execute(
        select(Item.role, Item.operator, Audit.reader_claims, Audit.evidence_checked)
        .join(Audit, Audit.item_id == Item.id)
        .where(Audit.run_id == run_id)
    ).all()
    groups = defaultdict(lambda: [0, 0, 0])
    for role, operator, reader, checked in rows:
        for key in {(role or "unlabeled", None), (role or "unlabeled", operator)}:
            g = groups[key]
            g[0] += 1
            g[1] += reader > 0
            g[2] += bool(checked)
    out = []
    for (role, operator), (n, reader, checked) in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1] or "")):
        out.append({"role": role, "operator": operator, "reader": rate(reader, n), "evidence_checked": rate(checked, n)})
    return {"run": run.name, "groups": out}


@app.get("/api/runs/{run_id}/audits")
def list_audits(
    run_id: int,
    role: str | None = None,
    operator: str | None = None,
    checked: bool | None = None,
    limit: int = Query(100, le=500),
    offset: int = 0,
    session: Session = Depends(get_session),
):
    q = select(Audit, Item).join(Item).where(Audit.run_id == run_id)
    if role:
        q = q.where(Item.role == role)
    if operator:
        q = q.where(Item.operator == operator)
    if checked is not None:
        q = q.where(Audit.evidence_checked == checked)
    rows = session.execute(q.order_by(Item.problem, Item.id).limit(limit).offset(offset)).all()
    return [
        {
            "id": a.id,
            "item_id": i.id,
            "problem": i.problem,
            "role": i.role,
            "operator": i.operator,
            "reader_claims": a.reader_claims,
            "evidence_checked": a.evidence_checked,
            "cost_usd": a.cost_usd,
        }
        for a, i in rows
    ]


@app.get("/api/audits/{audit_id}")
def audit_detail(audit_id: int, session: Session = Depends(get_session)):
    a = session.scalar(
        select(Audit)
        .where(Audit.id == audit_id)
        .options(selectinload(Audit.claims), selectinload(Audit.calls), selectinload(Audit.item))
    )
    if not a:
        raise HTTPException(404, "audit not found")
    i = a.item
    return {
        "id": a.id,
        "run": a.run.name,
        "item": {
            "id": i.id,
            "problem": i.problem,
            "role": i.role,
            "operator": i.operator,
            "mutation_detail": i.mutation_detail,
            "equivalence_bucket": i.equivalence_bucket,
            "informal": i.informal,
            "signature": i.signature,
        },
        "status": a.status,
        "finding_status": a.finding_status,
        "evidence_checked": a.evidence_checked,
        "cost_usd": a.cost_usd,
        "elapsed_seconds": a.elapsed_seconds,
        "claims": [
            {
                "claim_id": c.claim_id,
                "type": c.type,
                "probe_kind": c.probe_kind,
                "location": c.location,
                "edit_from": c.edit_from,
                "edit_to": c.edit_to,
                "explanation": c.explanation,
                "verdict": c.verdict,
            }
            for c in a.claims
        ],
        "calls": [
            {
                "role": m.role,
                "stage": m.stage,
                "model": m.model,
                "status": m.status,
                "input_tokens": m.input_tokens,
                "output_tokens": m.output_tokens,
                "cost_usd": m.cost_usd,
                "elapsed_seconds": m.elapsed_seconds,
            }
            for m in a.calls
        ],
    }
