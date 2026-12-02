from sqlalchemy import Boolean, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Run(Base):
    __tablename__ = "runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True)
    prompt_version: Mapped[str | None] = mapped_column(String(64))
    protocol_fingerprint: Mapped[str | None] = mapped_column(String(64))
    audits: Mapped[list["Audit"]] = relationship(back_populates="run", cascade="all, delete-orphan")


class Item(Base):
    __tablename__ = "items"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    problem: Mapped[str | None] = mapped_column(String(64), index=True)
    role: Mapped[str | None] = mapped_column(String(16))
    operator: Mapped[str | None] = mapped_column(String(32))
    mutation_detail: Mapped[str | None] = mapped_column(Text)
    equivalence_bucket: Mapped[str | None] = mapped_column(String(32))
    informal: Mapped[str | None] = mapped_column(Text)
    signature: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (Index("ix_items_role_operator", "role", "operator"),)


class Audit(Base):
    __tablename__ = "audits"
    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), index=True)
    item_id: Mapped[str] = mapped_column(ForeignKey("items.id"), index=True)
    status: Mapped[str | None] = mapped_column(String(32))
    finding_status: Mapped[str | None] = mapped_column(String(32))
    reader_claims: Mapped[int] = mapped_column(Integer, default=0)
    evidence_checked: Mapped[bool] = mapped_column(Boolean, default=False)
    elapsed_seconds: Mapped[float | None] = mapped_column(Float)
    cost_usd: Mapped[float | None] = mapped_column(Float)
    run: Mapped[Run] = relationship(back_populates="audits")
    item: Mapped[Item] = relationship()
    claims: Mapped[list["Claim"]] = relationship(back_populates="audit", cascade="all, delete-orphan")
    calls: Mapped[list["ModelCall"]] = relationship(back_populates="audit", cascade="all, delete-orphan")
    __table_args__ = (UniqueConstraint("run_id", "item_id"),)


class Claim(Base):
    __tablename__ = "claims"
    id: Mapped[int] = mapped_column(primary_key=True)
    audit_id: Mapped[int] = mapped_column(ForeignKey("audits.id", ondelete="CASCADE"), index=True)
    claim_id: Mapped[str] = mapped_column(String(80))
    type: Mapped[str | None] = mapped_column(String(32))
    probe_kind: Mapped[str | None] = mapped_column(String(32))
    location: Mapped[str | None] = mapped_column(Text)
    edit_from: Mapped[str | None] = mapped_column(Text)
    edit_to: Mapped[str | None] = mapped_column(Text)
    explanation: Mapped[str | None] = mapped_column(Text)
    verdict: Mapped[str | None] = mapped_column(String(32), index=True)
    audit: Mapped[Audit] = relationship(back_populates="claims")


class ModelCall(Base):
    __tablename__ = "model_calls"
    id: Mapped[int] = mapped_column(primary_key=True)
    audit_id: Mapped[int] = mapped_column(ForeignKey("audits.id", ondelete="CASCADE"), index=True)
    role: Mapped[str | None] = mapped_column(String(32))
    stage: Mapped[str | None] = mapped_column(String(32))
    provider: Mapped[str | None] = mapped_column(String(32))
    model: Mapped[str | None] = mapped_column(String(80))
    status: Mapped[str | None] = mapped_column(String(32))
    input_tokens: Mapped[int | None] = mapped_column(Integer)
    output_tokens: Mapped[int | None] = mapped_column(Integer)
    cost_usd: Mapped[float | None] = mapped_column(Float)
    elapsed_seconds: Mapped[float | None] = mapped_column(Float)
    audit: Mapped[Audit] = relationship(back_populates="calls")
