from app.models.search import (Platform, SocialProfile)
from app.services.evidence_service import (EvidenceService)
from app.services.normalization_service import (NormalizationService)

def create_evidence():
    original = SocialProfile(
        platform = Platform.INSTAGRAM,
        username = "@sentinel_lab",
        display_name = "   Sentinel Lab   ",
        url = "https://example.com/demo",
        source = "synthetic_lab_dataset"
    )

    normalizer = NormalizationService()
    normalized = normalizer.normalize_profile(original)
    service = EvidenceService()

    return service.create_evidence(original, normalized)


def test_evidence_creation():
    evidence = create_evidence()
    assert evidence.simulated is True
    assert len(evidence.content_hash) == 64
    assert evidence.raw_data["username"] == ("@sentinel_lab")
    assert evidence.normalized_data["username"] == ("sentinel_lab")


def test_evidence_integrity():
    service = EvidenceService()
    evidence = create_evidence()
    assert service.verify_integrity(evidence) is True


def test_modified_evidence():
    service = EvidenceService()
    evidence = create_evidence()
    evidence.raw_data["username"] = "modified"
    assert service.verify_integrity(evidence) is False


def test_deterministic_hash():
    service = EvidenceService()
    first = {"a": 1, "b": 2}
    second = {"b": 2, "a": 1}
    assert service.calculate_hash(first) == (service.calculate_hash(second))