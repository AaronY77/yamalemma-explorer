import json
import re
import sys
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import SessionLocal, engine
from .models import Audit, Base, Claim, Item, ModelCall, Run

THEOREM = re.compile(r"theorem\s+(\w+)")


def find_runs(root: Path):
    return sorted({p.parent.parent.parent for p in root.glob("**/items/*/audit.json")})


def load_key(run_dir: Path, root: Path):
    for d in [run_dir, *run_dir.parents]:
        key = d / "key.json"
        if key.exists():
            return {row["item_id"]: row for row in json.loads(key.read_text())}
        if d == root:
            break
    return {}


def upsert_item(session: Session, audit: dict, key_row: dict | None):
    data = audit.get("item") or {}
    item = session.get(Item, audit["item_id"]) or Item(id=audit["item_id"])
    match = THEOREM.search(data.get("declaration_source") or "")
    item.problem = (key_row or {}).get("group") or (match.group(1) if match else None)
    item.informal = data.get("informal")
    item.signature = data.get("signature_source")
    if key_row:
        item.role = key_row.get("role")
        item.operator = key_row.get("operator")
        mutation = key_row.get("mutation") or {}
        item.mutation_detail = mutation.get("detail")
        item.equivalence_bucket = (key_row.get("equivalence") or {}).get("bucket")
    session.add(item)
    return item


def build_audit(run: Run, audit: dict):
    claims = []
    checked = False
    for c in audit.get("claims") or []:
        claim = c.get("claim") or {}
        adj = c.get("adjudication") or {}
        edit = claim.get("edit") or {}
        verdict = adj.get("evidence_verdict")
        checked = checked or verdict == "EVIDENCE-CHECKED"
        claims.append(Claim(
            claim_id=claim.get("id", ""),
            type=claim.get("type"),
            probe_kind=claim.get("template_kind"),
            location=claim.get("location"),
            edit_from=edit.get("from"),
            edit_to=edit.get("to"),
            explanation=claim.get("explanation"),
            verdict=verdict,
        ))
    calls = []
    for m in audit.get("model_calls") or []:
        request = m.get("request") or {}
        profile = request.get("profile") or {}
        usage = m.get("usage") or {}
        calls.append(ModelCall(
            role=request.get("role"),
            stage=request.get("stage"),
            provider=profile.get("provider"),
            model=profile.get("model"),
            status=m.get("status"),
            input_tokens=usage.get("input"),
            output_tokens=usage.get("output"),
            cost_usd=m.get("new_cost_usd"),
            elapsed_seconds=m.get("elapsed_seconds"),
        ))
    return Audit(
        run=run,
        item_id=audit["item_id"],
        status=audit.get("status"),
        finding_status=audit.get("finding_status"),
        reader_claims=len(audit.get("reader_claims") or []),
        evidence_checked=checked,
        elapsed_seconds=audit.get("elapsed_seconds"),
        cost_usd=audit.get("new_cost_usd"),
        claims=claims,
        calls=calls,
    )


def ingest(root: Path, session: Session):
    counts = {}
    for run_dir in find_runs(root):
        name = run_dir.relative_to(root).as_posix()
        key = load_key(run_dir, root)
        existing = session.scalar(select(Run).where(Run.name == name))
        if existing:
            session.delete(existing)
            session.flush()
        run = Run(name=name)
        session.add(run)
        audits = [json.loads(p.read_text()) for p in sorted(run_dir.glob("items/*/audit.json"))]
        for a in audits:
            upsert_item(session, a, key.get(a["item_id"]))
            run.prompt_version = run.prompt_version or a.get("prompt_version")
            run.protocol_fingerprint = run.protocol_fingerprint or a.get("protocol_fingerprint")
        session.flush()
        for a in audits:
            session.add(build_audit(run, a))
        counts[name] = len(audits)
    session.commit()
    return counts


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        print("usage: python -m explorer.ingest <experiments-dir>")
        return 2
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        for name, n in ingest(Path(argv[0]), session).items():
            print(f"{name}: {n} audits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
