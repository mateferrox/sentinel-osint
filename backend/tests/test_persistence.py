import os
from uuid import uuid4
import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import (create_async_engine, async_sessionmaker)
from app.db.base import Base
from app.db.models import AnalysisRecord
from app.models.analysis import AnalysisResponse
from app.repositories.analysis_repository import (AnalysisRepository)
from app.services.persistence_service import (PersistenceService)

@pytest_asyncio.fixture
async def db_session():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured")
    
    if make_url(database_url).database != "sentinel_test":
        pytest.fail("Tests require sentinel_test database")

    engine = create_async_engine(database_url)

    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        factory = async_sessionmaker(engine, expire_on_commit = False)
        
        async with factory() as session:
            yield session
    
    finally:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        
        await engine.dispose()


def create_lab_analysis():
    return AnalysisResponse(
        search_id = str(uuid4()),
        status = "completed",
        simulated = True,
        total_results = 0,
        raw_results = 0,
        profiles = [],
        providers = [],
        evidences = [],
        verification_reports = [],
        duration_ms = 10.0
    )

@pytest.mark.asyncio
async def test_save_analysis(db_session):
    analysis = create_lab_analysis()
    service = PersistenceService(db_session)
    analysis_id = await service.save_analysis(analysis)
    repository = AnalysisRepository(db_session)
    record = await repository.get_by_id(analysis_id)

    assert record is not None
    assert record.id == analysis.search_id
    assert record.simulated is True


@pytest.mark.asyncio
async def test_list_analyses(db_session):
    service = PersistenceService(db_session)

    await service.save_analysis(create_lab_analysis())
    await service.save_analysis(create_lab_analysis())

    repository = AnalysisRepository(db_session)

    records = await repository.list_recent(limit = 1)

    assert len(records) == 1


@pytest.mark.asyncio
async def test_missing_analysis(db_session):
    repository = AnalysisRepository(db_session)
    record = await repository.get_by_id(str(uuid4()))
    assert record is None


@pytest.mark.asyncio
async def test_reject_non_lab_analysis(db_session):
    analysis = create_lab_analysis()
    analysis.simulated = False
    service = PersistenceService(db_session)

    with pytest.raises(ValueError):
        await service.save_analysis(analysis)


@pytest.mark.asyncio
async def test_transaction_rollback(db_session):
    analysis = create_lab_analysis()
    repository = AnalysisRepository(db_session)

    with pytest.raises(RuntimeError):
        async with db_session.begin():
            await repository.create(analysis)
            raise RuntimeError("Simulated transaction failure")
    
    result = await db_session.execute(
        select(AnalysisRecord).where(AnalysisRecord.id == analysis.search_id)
    )

    assert result.scalar_one_or_none() is None