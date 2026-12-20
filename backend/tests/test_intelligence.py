from uuid import uuid4
import pytest
from app.ai.context_builder import (ContextBuilder)
from app.ai.providers.mock_provider import (MockAIProvider)
from app.ai.engine import (IntelligenceEngine)
from app.ai.validator import (IntelligenceOutputValidator, OutputValidationError)
from app.models.intelligence import (IntelligenceOutput, IntelligenceFinding, FindingCategory, FindingSeverity)


def create_lab_reports():
    return [
        {
            "simulated": True,
            "status": "valid",
            "quality_score": 100.0,
            "source_reliability": "laboratory",
            "rules": [
                {
                    "rule_id": "INT-001",
                    "status": "passed",
                    "severity": "info"
                }
            ],
            "raw_data": {
                "username": "private_test_value"
            }
        }
    ]


def test_context_minimization():
    context = ContextBuilder().build(create_lab_reports())
    serialized = ContextBuilder.serialize(context)

    assert "private_test_value" not in serialized
    assert "raw_data" not in serialized
    assert context.included_evidences == 1


def test_content_hash():
    context = ContextBuilder().build(create_lab_reports())
    first_hash = ContextBuilder.calculate_hash(context)
    second_hash = ContextBuilder.calculate_hash(context)

    assert first_hash == second_hash
    assert len(first_hash) == 64


def test_context_limit():
    reports = create_lab_reports() * 10
    builder = ContextBuilder(max_evidences = 3)
    context = builder.build(reports)

    assert context.total_evidences == 10
    assert context.included_evidences == 3
    assert context.truncated is True


def test_reject_non_lab_context():
    reports = create_lab_reports()
    reports[0]["simulated"] = False

    with pytest.raises(ValueError):
        ContextBuilder().build(reports)


@pytest.mark.asyncio
async def test_mock_provider():
    context = ContextBuilder().build(create_lab_reports())
    provider = MockAIProvider()
    result = await provider.generate(context)

    assert result.provider == "mock"
    assert result.usage.total_tokens == 0
    assert result.output.findings == []