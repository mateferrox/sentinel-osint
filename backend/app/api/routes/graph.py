from typing import Literal
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.db.models import (AnalysisRecord, EvidenceRecord, VerificationRecord, ProviderRecord, IntelligenceRecord,)

router = APIRouter(prefix="/graph", tags=["Graph Intelligence"])

Kind = Literal["analysis", "provider", "evidence", "verification", "report"]

class GraphNode(BaseModel):
    id: str
    kind: Kind
    title: str
    status: str
    detail: str


class GraphEdge(BaseModel):
    source: str
    target: str
    label: str


class GraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    simulated: Literal[True] = True


@router.get("/{analysis_id}", response_model=GraphResponse)
async def get_graph(analysis_id: UUID, db: AsyncSession = Depends(get_db),) -> GraphResponse:
    aid = str(analysis_id)
    analysis = await db.get(AnalysisRecord, aid)

    if analysis is None or not analysis.simulated:
        raise HTTPException(404, "Laboratory analysis not found")

    evidence = (await db.scalars(
        select(EvidenceRecord).where(EvidenceRecord.analysis_id == aid)
        .order_by(EvidenceRecord.id)
    )).all()

    if any(e.payload.get("simulated") is not True for e in evidence):
        raise HTTPException(422, "Unsupported evidence")
    
    providers = (await db.scalars(
        select(ProviderRecord).where(ProviderRecord.analysis_id == aid)
        .order_by(ProviderRecord.id)
    )).all()

    checks = (await db.scalars(
        select(VerificationRecord).join(
            EvidenceRecord, VerificationRecord.evidence_id == EvidenceRecord.id
        ).where(EvidenceRecord.analysis_id == aid)
        .order_by(VerificationRecord.id)
    )).all()

    if any(c.payload.get("simulated") is not True for c in checks):
        raise HTTPException(422, "Unsupported verification")
    
    reports = (await db.scalars(
        select(IntelligenceRecord).where(
            IntelligenceRecord.analysis_id == aid,
            IntelligenceRecord.simulated.is_(True),
        ).order_by(IntelligenceRecord.id)
    )).all()

    nodes: list[GraphNode] = []
    edges: list[GraphEdge] = []
    root = f"analysis:{aid}"

    def add(id: str, kind: Kind, title: str, status: str, detail: str):
        nodes.append(GraphNode(
            id=id, kind=kind, title=title, status=status, detail=detail
        ))

    def link(source: str, target: str, label: str):
        edges.append(GraphEdge(source=source, target=target, label=label))

    add(root, "analysis", f"LAB {aid[:8]}", analysis.status, "Analisi sintetica. Nessuna identità verificata.")

    for p in providers:
        pid = f"provider:{p.id}"
        platform = p.payload.get("platform", "unknown")
        add(pid, "provider", str(platform), str(p.payload.get("status", "unknown")), f"Record acquisiti: {p.payload.get('total_results', 0)}")
        link(root, pid, "esegue")

    for e in evidence:
        eid = f"evidence:{e.id}"
        add(eid, "evidence", f"EV {e.id[:8]}", str(e.payload.get("status", "unverified")), f"SHA-256: {e.content_hash}")
        
        link(root, eid, "contiene")

    for c in checks:
        cid = f"verification:{c.id}"
        add(cid, "verification", f"Verifica {c.id[:8]}", c.status, f"Qualità tecnica: {c.quality_score if c.quality_score is not None else 'N/D'}")
        link(f"evidence:{c.evidence_id}", cid, "valutata da")

    for r in reports:
        rid = f"report:{r.id}"
        add(rid, "report", f"AI {r.id[:8]}", "needs_review", f"Provider: {r.provider}. Revisione umana richiesta.")
        link(root, rid, "report AI")
        
    return GraphResponse(nodes=nodes, edges=edges)