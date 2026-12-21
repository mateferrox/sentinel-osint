from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
import pytest
from fastapi import HTTPException
from app.api.routes.graph import get_graph


@pytest.mark.asyncio
async def test_graph_documented_relationships():
    aid, eid, vid, pid, rid = [str(uuid4()) for _ in range(5)]
    db = AsyncMock()
    db.get.return_value = SimpleNamespace(simulated=True, status="completed")

    def result(rows):
        value = MagicMock()
        value.all.return_value = rows
        return value

    db.scalars.side_effect = [
        result([SimpleNamespace(id=eid, content_hash="a" * 64, payload={"simulated": True, "status": "unverified"})]),
        result([SimpleNamespace(id=pid, payload={"platform": "instagram", "status": "completed", "total_results": 1})]),
        result([SimpleNamespace(id=vid, evidence_id=eid, status="valid", quality_score=100, payload={"simulated": True})]),
        result([SimpleNamespace(id=rid, provider="mock")]),
    ]
    from uuid import UUID
    graph = await get_graph(UUID(aid), db)

    assert len(graph.nodes) == 5
    assert len(graph.edges) == 4
    ids = {node.id for node in graph.nodes}
    assert all(edge.source in ids and edge.target in ids for edge in graph.edges)
    assert any(edge.source == f"evidence:{eid}" and edge.target == f"verification:{vid}" for edge in graph.edges)
    assert not any(edge.source == f"provider:{pid}" and edge.target == f"evidence:{eid}" for edge in graph.edges)


@pytest.mark.asyncio
async def test_graph_not_found():
    db = AsyncMock()
    db.get.return_value = None
    with pytest.raises(HTTPException) as exc:
        await get_graph(uuid4(), db)
    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_graph_reject_non_lab_analysis():
    db = AsyncMock()
    db.get.return_value = SimpleNamespace(simulated=False)
    with pytest.raises(HTTPException) as exc:
        await get_graph(uuid4(), db)
    assert exc.value.status_code == 404
    db.scalars.assert_not_called()