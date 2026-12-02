from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import func, select

from explorer.api import app
from explorer.ingest import ingest
from explorer.models import Audit, Claim, Item

FIXTURES = Path(__file__).parent / "fixtures"


def test_ingest_loads_every_audit(session):
    counts = ingest(FIXTURES, session)
    assert counts == {"study/run": 6}
    assert session.scalar(select(func.count(Item.id))) == 6
    roles = set(session.scalars(select(Item.role)))
    assert roles == {"mutant", "original"}


def test_ingest_is_idempotent(session):
    ingest(FIXTURES, session)
    ingest(FIXTURES, session)
    assert session.scalar(select(func.count(Audit.id))) == 6


def test_checked_flag_matches_claim_verdicts(session):
    ingest(FIXTURES, session)
    for audit in session.scalars(select(Audit)):
        verdicts = {c.verdict for c in session.scalars(select(Claim).where(Claim.audit_id == audit.id))}
        assert audit.evidence_checked == ("EVIDENCE-CHECKED" in verdicts)


def test_api_summary_and_filters(session):
    ingest(FIXTURES, session)
    client = TestClient(app)
    runs = client.get("/api/runs").json()
    assert [r["name"] for r in runs] == ["study/run"]
    run_id = runs[0]["id"]
    summary = client.get(f"/api/runs/{run_id}/summary").json()
    totals = {g["role"]: g for g in summary["groups"] if g["operator"] is None}
    assert totals["mutant"]["reader"]["n"] == 3
    assert totals["original"]["evidence_checked"]["hits"] == 1
    checked = client.get(f"/api/runs/{run_id}/audits", params={"checked": True}).json()
    assert len(checked) == 2
    detail = client.get(f"/api/audits/{checked[0]['id']}").json()
    assert any(c["verdict"] == "EVIDENCE-CHECKED" for c in detail["claims"])
    assert client.get("/api/audits/999999").status_code == 404
